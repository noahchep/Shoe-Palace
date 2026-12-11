import json
import re
import requests
from django.db import transaction
from django.db.models import F
from django.http import HttpResponse, JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.conf import settings
from django.apps import apps
from django.shortcuts import get_object_or_404, redirect, render

from . import mpesa
from .models import Order, OrderItem


def _find_size_model():
    for model in apps.get_app_config('app').get_models():
        names = {f.name for f in model._meta.get_fields()}
        if {'size', 'stock'} <= names:
            return model
    raise RuntimeError("No model with 'size' and 'stock' fields found in app.models")


SizeStock = _find_size_model()


def _parent(obj):
    for f in obj._meta.get_fields():
        if f.many_to_one:
            return getattr(obj, f.name)
    return None


def build_cart(request):
    cart = request.session.get('cart', {})
    items, total = [], 0
    for size_id, qty in cart.items():
        size = SizeStock.objects.filter(id=size_id).first()
        if size is None:
            continue
        variant = _parent(size)
        shoe = _parent(variant)
        price = getattr(variant, 'price', None) or getattr(shoe, 'base_price', 0)
        subtotal = price * qty
        total += subtotal
        items.append({
            'id': size.id, 'name': shoe.name,
            'color': getattr(variant, 'color', ''), 'size': size.size,
            'qty': qty, 'price': price, 'subtotal': subtotal,
        })
    return items, total


def normalize_phone(raw):
    """Turn 0712345678, +254712345678 or 712345678 into 254712345678."""
    digits = re.sub(r'\D', '', raw)
    if digits.startswith('0') and len(digits) == 10:
        digits = '254' + digits[1:]
    elif len(digits) == 9 and digits[0] in '71':
        digits = '254' + digits
    if re.fullmatch(r'254[71]\d{8}', digits):
        return digits
    return None


def add_to_cart(request):
    if request.method != 'POST':
        return redirect('catalog:product_list')
    size = get_object_or_404(SizeStock, id=request.POST.get('size_stock_id'))
    try:
        qty = max(1, int(request.POST.get('quantity', 1)))
    except ValueError:
        qty = 1
    cart = request.session.get('cart', {})
    key = str(size.id)
    cart[key] = min(cart.get(key, 0) + qty, size.stock)
    request.session['cart'] = cart
    return redirect('cart:detail')


def remove_from_cart(request, size_id):
    cart = request.session.get('cart', {})
    cart.pop(str(size_id), None)
    request.session['cart'] = cart
    return redirect('cart:detail')


def cart_detail(request):
    items, total = build_cart(request)
    return render(request, 'cart/cart.html', {'items': items, 'total': total})


@login_required
def checkout(request):
    items, total = build_cart(request)
    if not items:
        return redirect('cart:detail')

    error = None
    if request.method == 'POST':
        name = request.POST.get('full_name', '').strip()
        phone = normalize_phone(request.POST.get('phone', ''))

        # Get the location choice (e.g., 'pickup', 'delivery')
        location_choice = request.POST.get('delivery_location', '').strip()
        # Get the specific address if they chose delivery
        address = request.POST.get('delivery_address', '').strip()

        if not name:
            error = 'Please enter your name.'
        elif not phone:
            error = 'Enter a valid Safaricom number, e.g. 0712345678.'
        elif location_choice == 'delivery' and not address:
            error = 'Please enter your delivery address.'
        else:
            # 1. Calculate the Fee
            fee = 0.0

            if location_choice == 'delivery':
                fee = 5.0  # Force Home Delivery fee
            else:
                # Extract fee from the LOCATION_CHOICES string (e.g., "CBD Pickup (KES 0)")
                for key, display_name in Order.LOCATION_CHOICES:
                    if key == location_choice:
                        match = re.search(r'KES (\d+)', display_name)
                        if match:
                            fee = float(match.group(1))
                        break

            grand_total = float(total) + fee

            # 2. Determine what to save in the 'delivery_location' field
            # If they chose delivery, we want the admin to see the actual street/estate.
            # If it's pickup, we just show the pickup point name.
            if location_choice == 'delivery':
                final_location = address
            else:
                # Get the display name for the pickup point (e.g., "CBD Pickup")
                final_location = dict(Order.LOCATION_CHOICES).get(location_choice, location_choice)

            # 3. Create the Order
            order = Order.objects.create(
                user=request.user,  # <-- Save the logged-in user
                full_name=name,
                phone=phone,
                total=grand_total,
                delivery_location=final_location,  # This is what the Admin will see!
                delivery_fee=fee,
                delivery_address=address  # Keep the original address field too, just in case
            )

            for i in items:
                OrderItem.objects.create(
                    order=order, size_stock_id=i['id'], name=i['name'],
                    color=i['color'], size=i['size'], price=i['price'],
                    quantity=i['qty'],
                )
            return redirect('cart:pay', order_id=order.id)

    # Pass the choices to the template to render the dropdown
    locations = Order.LOCATION_CHOICES
    return render(request, 'cart/checkout.html',
                  {'items': items, 'total': total, 'error': error, 'locations': locations})


def pay(request, order_id):
    order = get_object_or_404(Order, id=order_id)

    if order.status == 'paid':
        request.session['cart'] = {}
        return render(request, 'cart/pay.html', {'order': order})

    error, waiting = None, False
    if request.method == 'POST':
        try:
            resp = mpesa.stk_push(
                phone=order.phone, amount=order.total,
                reference=f'ORDER{order.id}', description='ShoePalace',
            )
        except requests.RequestException:
            resp = {}
            error = 'Could not reach M-Pesa. Please try again.'

        if resp.get('ResponseCode') == '0':
            order.status = 'pending'
            order.mpesa_checkout_id = resp['CheckoutRequestID']
            order.result_desc = ''
            order.save()
            waiting = True
        elif not error:
            error = resp.get('errorMessage') or resp.get('ResponseDescription') or 'M-Pesa request failed.'

    return render(request, 'cart/pay.html',
                  {'order': order, 'error': error, 'waiting': waiting})


def payment_status(request, order_id):
    order = get_object_or_404(Order, id=order_id)
    return JsonResponse({'status': order.status})


def receipt(request, order_id):
    """View for the customer to see and print their receipt."""
    order = get_object_or_404(Order, id=order_id)
    return render(request, 'cart/receipt.html', {'order': order})


@csrf_exempt
def payment_callback(request):
    if request.method != 'POST':
        return HttpResponse(status=405)
    try:
        data = json.loads(request.body)['Body']['stkCallback']
    except (ValueError, KeyError, TypeError):
        return JsonResponse({'ResultCode': 1, 'ResultDesc': 'Bad payload'})

    order = Order.objects.filter(mpesa_checkout_id=data.get('CheckoutRequestID')).first()
    if order and order.status == 'pending':
        if data.get('ResultCode') == 0:
            items = data.get('CallbackMetadata', {}).get('Item', [])
            meta = {i.get('Name'): i.get('Value') for i in items}

            with transaction.atomic():
                order.status = 'paid'
                order.mpesa_receipt = str(meta.get('MpesaReceiptNumber', ''))
                order.save()

                # Deduct stock
                for item in order.items.all():
                    SizeStock.objects.filter(
                        id=item.size_stock_id, stock__gte=item.quantity
                    ).update(stock=F('stock') - item.quantity)

            # --- Send Email Notification ---
            try:
                subject = f"ShoePalace Order #{order.id} - Payment Received"
                message = f"""
Hello {order.full_name},

Thank you for your purchase at ShoePalace!

Order Summary:
- Order Number: #{order.id}
- Total Paid: KES {order.total}
- M-Pesa Receipt: {order.mpesa_receipt}
- Pickup/Delivery: {order.get_delivery_location_display()}
{' - Address: ' + order.delivery_address if order.delivery_address else ''}

You can view your receipt by clicking the link below:
https://shoe-palace.onrender.com/cart/receipt/{order.id}/

Thank you for shopping with us!
ShoePalace Team
                """

                # Fetch the email from the logged-in user's profile
                recipient_email = order.user.email if order.user and order.user.email else settings.DEFAULT_FROM_EMAIL

                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,  # Your verified Resend sender
                    [recipient_email],  # Send to the customer's profile email
                    fail_silently=False,
                )
            except Exception as e:
                print(f"Email failed to send: {e}")
            # --------------------------------

        else:
            order.status = 'failed'
            order.result_desc = data.get('ResultDesc', '')[:255]
            order.save()

    return JsonResponse({'ResultCode': 0, 'ResultDesc': 'Accepted'})