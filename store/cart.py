
from decimal import Decimal

from django.conf import settings

from .models import Book


class Cart:
    def __init__(self, request):
        self.session = request.session
        cart = self.session.get(settings.CART_SESSION_ID)

        if cart is None:
            cart = {}
            self.session[settings.CART_SESSION_ID] = cart

        self.cart = cart

    def add(self, book, quantity=1, override_quantity=False):
        book_id = str(book.id)

        if book_id not in self.cart:
            self.cart[book_id] = {
                'quantity': 0,
                'price': str(book.price),
            }

        if override_quantity:
            self.cart[book_id]['quantity'] = quantity
        else:
            self.cart[book_id]['quantity'] += quantity

        self.save()

    def remove(self, book):
        book_id = str(book.id)

        if book_id in self.cart:
            del self.cart[book_id]
            self.save()

    def save(self):
        self.session.modified = True

    def clear(self):
        self.session.pop(settings.CART_SESSION_ID, None)
        self.cart = {}
        self.save()

    def __iter__(self):
        book_ids = list(self.cart.keys())
        books = Book.objects.filter(id__in=book_ids)

        existing_ids = {str(book.id) for book in books}

        for book_id in list(self.cart.keys()):
            if book_id not in existing_ids:
                del self.cart[book_id]
                self.save()

        for book in books:
            item = self.cart[str(book.id)]

            yield {
                'book': book,
                'quantity': item['quantity'],
                'price': Decimal(item['price']),
                'total_price': Decimal(item['price']) * item['quantity'],
            }

    def __len__(self):
        return sum(item['quantity'] for item in self.cart.values())

    def get_total_price(self):
        return sum(
            (
                Decimal(item['price']) * item['quantity']
                for item in self.cart.values()
            ),
            Decimal('0.00')
        )
