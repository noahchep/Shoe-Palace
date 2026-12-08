from django.shortcuts import render, get_object_or_404, redirect
from django.contrib import messages
from .models import Shoe, Brand, Category, SizeStock
from orders.cart import Cart
from django.contrib.auth.forms import UserCreationForm
from django.urls import reverse_lazy
from django.views import generic
from .forms import CustomUserCreationForm

def product_list(request):
    # Start with all active shoes
    shoes = Shoe.objects.filter(is_active=True).select_related('brand', 'category')

    # Get filter parameters from URL query string
    brand_slug = request.GET.get('brand')
    category_slug = request.GET.get('category')
    gender = request.GET.get('gender')
    size = request.GET.get('size')
    search_query = request.GET.get('q')

    # Apply filters
    if brand_slug:
        shoes = shoes.filter(brand__slug=brand_slug)
    if category_slug:
        shoes = shoes.filter(category__slug=category_slug)
    if gender:
        shoes = shoes.filter(gender=gender)
    if size:
        # Filter shoes that have a variant with this specific size AND stock > 0
        shoes = shoes.filter(
            variants__sizes__size=size,
            variants__sizes__stock__gt=0
        ).distinct()
    if search_query:
        shoes = shoes.filter(name__icontains=search_query)

    # Data for sidebar filters
    context = {
        'shoes': shoes,
        'brands': Brand.objects.all(),
        'categories': Category.objects.all(),
        'genders': Shoe.Gender.choices,
        'sizes': SizeStock.objects.values_list('size', flat=True).distinct().order_by('size'),
        'selected_brand': brand_slug,
        'selected_category': category_slug,
        'selected_gender': gender,
        'selected_size': size,
    }
    return render(request, 'catalog/product_list.html', context)


def product_detail(request, slug):
    # Fetch the specific shoe by its slug, or return a 404 error
    shoe = get_object_or_404(Shoe, slug=slug, is_active=True)

    # Get all active variants (colors) for this shoe
    variants = shoe.variants.filter(is_active=True)

    context = {
        'shoe': shoe,
        'variants': variants,
    }
    return render(request, 'catalog/product_detail.html', context)


def cart_add(request, size_stock_id):
    cart = Cart(request)
    if request.method == 'POST':
        quantity = int(request.POST.get('quantity', 1))
        cart.add(size_stock_id=size_stock_id, quantity=quantity)
        messages.success(request, "Item added to cart!")

    # Fetch the shoe slug to redirect back to the product page
    size_stock = get_object_or_404(SizeStock, id=size_stock_id)
    return redirect('catalog:product_detail', slug=size_stock.variant.shoe.slug)

class RegisterView(generic.CreateView):
    form_class = CustomUserCreationForm
    success_url = reverse_lazy('login')
    template_name = 'registration/register.html'