from decimal import Decimal
from app.models import SizeStock


class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get('cart')
        if not cart:
            cart = self.session['cart'] = {}
        self.cart = cart

    def add(self, size_stock_id, quantity=1):
        size_stock_id = str(size_stock_id)
        if size_stock_id not in self.cart:
            self.cart[size_stock_id] = {'quantity': 0}

        self.cart[size_stock_id]['quantity'] += quantity
        self.save()

    def remove(self, size_stock_id):
        size_stock_id = str(size_stock_id)
        if size_stock_id in self.cart:
            del self.cart[size_stock_id]
            self.save()

    def save(self):
        self.session.modified = True

    def __iter__(self):
        size_stock_ids = self.cart.keys()
        size_stocks = SizeStock.objects.filter(id__in=size_stock_ids)

        cart = self.cart.copy()
        for size_stock in size_stocks:
            cart[str(size_stock.id)]['size_stock'] = size_stock

        for item in cart.values():
            item['price'] = Decimal(item['size_stock'].variant.price)
            item['total_price'] = item['price'] * item['quantity']
            yield item

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        return sum(Decimal(item['size_stock'].variant.price) * item['quantity'] for item in self.cart.values())