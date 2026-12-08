
import pytest
from decimal import Decimal

from store.factories import (
    CategoryFactory,
    BookFactory,
    OrderFactory,
    OrderItemFactory,
)


@pytest.mark.django_db
def test_category_str():
    category = CategoryFactory(name="Fantasy")
    assert str(category) == "Fantasy"


@pytest.mark.django_db
def test_book_str():
    book = BookFactory(title="The Witcher")
    assert str(book) == "The Witcher"


@pytest.mark.django_db
def test_order_default_status():
    order = OrderFactory()
    assert order.status == "pending"


@pytest.mark.django_db
def test_order_str():
    order = OrderFactory()
    assert str(order) == f"Замовлення #{order.id}"


@pytest.mark.django_db
def test_order_item_str():
    item = OrderItemFactory()
    assert str(item) == item.book.title


@pytest.mark.django_db
def test_order_item_get_cost():
    item = OrderItemFactory(
        price=Decimal("100.00"),
        quantity=3
    )
    assert item.get_cost() == Decimal("300.00")


@pytest.mark.django_db
def test_order_get_total_cost():
    order = OrderFactory()
    OrderItemFactory(
        order=order,
        price=Decimal("100.00"),
        quantity=2
    )
    OrderItemFactory(
        order=order,
        price=Decimal("50.00"),
        quantity=1
    )
    assert order.get_total_cost() == Decimal("250.00")


@pytest.mark.django_db
def test_category_unique_slug():
    CategoryFactory(slug="unique-category")

    with pytest.raises(Exception):
        CategoryFactory(slug="unique-category")


@pytest.mark.django_db
def test_book_category_relationship():
    book = BookFactory()
    assert book.category.books.count() == 1


@pytest.mark.django_db
def test_book_stock():
    book = BookFactory(stock=0)
    assert book.stock == 0


from django.test import RequestFactory
from django.contrib.sessions.backends.db import SessionStore
from store.cart import Cart
from user_auth.forms import RegisterForm
from user_auth.models import CustomUser


@pytest.mark.django_db
def test_cart_add_book():
    request = RequestFactory().get("/")
    request.session = SessionStore()
    cart = Cart(request)
    book = BookFactory(price=Decimal("100.00"))

    cart.add(book)

    assert len(cart) == 1


@pytest.mark.django_db
def test_cart_add_book_increases_quantity():
    request = RequestFactory().get("/")
    request.session = SessionStore()
    cart = Cart(request)
    book = BookFactory()

    cart.add(book)
    cart.add(book)

    assert len(cart) == 2


@pytest.mark.django_db
def test_cart_override_quantity():
    request = RequestFactory().get("/")
    request.session = SessionStore()
    cart = Cart(request)
    book = BookFactory()

    cart.add(book, quantity=5, override_quantity=True)

    assert len(cart) == 5


@pytest.mark.django_db
def test_cart_remove_book():
    request = RequestFactory().get("/")
    request.session = SessionStore()
    cart = Cart(request)
    book = BookFactory()

    cart.add(book)
    cart.remove(book)

    assert len(cart) == 0


@pytest.mark.django_db
def test_cart_clear():
    request = RequestFactory().get("/")
    request.session = SessionStore()
    cart = Cart(request)
    book = BookFactory()

    cart.add(book)
    cart.clear()

    assert len(cart) == 0


@pytest.mark.django_db
def test_cart_total_price():
    request = RequestFactory().get("/")
    request.session = SessionStore()
    cart = Cart(request)
    book = BookFactory(price=Decimal("100.00"))

    cart.add(book, quantity=3)

    assert cart.get_total_price() == Decimal("300.00")


@pytest.mark.django_db
def test_cart_length():
    request = RequestFactory().get("/")
    request.session = SessionStore()
    cart = Cart(request)

    book1 = BookFactory()
    book2 = BookFactory()

    cart.add(book1, quantity=2)
    cart.add(book2, quantity=3)

    assert len(cart) == 5


@pytest.mark.django_db
def test_register_form_valid():
    form = RegisterForm(data={
        "username": "testuser",
        "email": "test@example.com",
        "password1": "StrongPass123!",
        "password2": "StrongPass123!",
    })

    assert form.is_valid()


@pytest.mark.django_db
def test_register_form_password_mismatch():
    form = RegisterForm(data={
        "username": "testuser",
        "email": "test@example.com",
        "password1": "StrongPass123!",
        "password2": "DifferentPass123!",
    })

    assert not form.is_valid()


@pytest.mark.django_db
def test_register_form_invalid_email():
    form = RegisterForm(data={
        "username": "testuser",
        "email": "not-an-email",
        "password1": "StrongPass123!",
        "password2": "StrongPass123!",
    })

    assert not form.is_valid()
