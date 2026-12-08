
import pytest
from decimal import Decimal
from django.urls import reverse

from store.factories import CategoryFactory, BookFactory, UserFactory
from store.models import Book


@pytest.mark.django_db
def test_book_list_page(client):
    BookFactory()
    response = client.get(reverse("store:book_list"))
    assert response.status_code == 200


@pytest.mark.django_db
def test_book_list_shows_books(client):
    book = BookFactory(title="Integration Book")
    response = client.get(reverse("store:book_list"))
    assert response.status_code == 200
    assert book in response.context["books"]


@pytest.mark.django_db
def test_book_list_min_price_filter(client):
    cheap = BookFactory(price=Decimal("50.00"))
    expensive = BookFactory(price=Decimal("200.00"))
    response = client.get(reverse("store:book_list"), {"min_price": "100"})
    books = list(response.context["books"])
    assert expensive in books
    assert cheap not in books


@pytest.mark.django_db
def test_book_list_max_price_filter(client):
    cheap = BookFactory(price=Decimal("50.00"))
    expensive = BookFactory(price=Decimal("200.00"))
    response = client.get(reverse("store:book_list"), {"max_price": "100"})
    books = list(response.context["books"])
    assert cheap in books
    assert expensive not in books


@pytest.mark.django_db
def test_book_list_category_filter(client):
    category = CategoryFactory()
    matching = BookFactory(category=category)
    BookFactory()
    response = client.get(
        reverse("store:book_list"),
        {"category": str(category.id)}
    )
    books = list(response.context["books"])
    assert matching in books
    assert len(books) == 1


@pytest.mark.django_db
def test_book_detail_page(client):
    book = BookFactory()
    response = client.get(reverse("store:book_detail", args=[book.id]))
    assert response.status_code == 200
    assert response.context["book"] == book


@pytest.mark.django_db
def test_book_detail_not_found(client):
    response = client.get(reverse("store:book_detail", args=[999999]))
    assert response.status_code == 404


@pytest.mark.django_db
def test_book_create(client):
    category = CategoryFactory()
    response = client.post(
        reverse("store:book_create"),
        {
            "title": "New Integration Book",
            "author": "Test Author",
            "price": "150.00",
            "description": "Test description",
            "stock": 10,
            "category": category.id,
        },
    )
    assert response.status_code == 302
    assert Book.objects.filter(title="New Integration Book").exists()


@pytest.mark.django_db
def test_book_update(client):
    book = BookFactory(title="Old Title")
    response = client.post(
        reverse("store:book_update", args=[book.id]),
        {
            "title": "Updated Title",
            "author": book.author,
            "price": str(book.price),
            "description": book.description,
            "stock": book.stock,
            "category": book.category.id,
        },
    )
    assert response.status_code == 302
    book.refresh_from_db()
    assert book.title == "Updated Title"


@pytest.mark.django_db
def test_book_delete(client):
    book = BookFactory()
    response = client.post(reverse("store:book_delete", args=[book.id]))
    assert response.status_code == 302
    assert not Book.objects.filter(id=book.id).exists()


@pytest.mark.django_db
def test_cart_detail_page(client):
    response = client.get(reverse("store:cart_detail"))
    assert response.status_code == 200


@pytest.mark.django_db
def test_cart_add_book(client):
    book = BookFactory()
    response = client.get(reverse("store:cart_add", args=[book.id]))
    assert response.status_code == 302
    cart = client.session.get("cart", {})
    assert str(book.id) in cart


@pytest.mark.django_db
def test_cart_remove_book(client):
    book = BookFactory()
    client.get(reverse("store:cart_add", args=[book.id]))
    response = client.get(reverse("store:cart_remove", args=[book.id]))
    assert response.status_code == 302
    cart = client.session.get("cart", {})
    assert str(book.id) not in cart


@pytest.mark.django_db
def test_order_create_requires_login(client):
    response = client.get(reverse("store:order_create"))
    assert response.status_code == 302


@pytest.mark.django_db
def test_order_create_empty_cart_redirects_to_cart(client):
    user = UserFactory()
    client.force_login(user)

    response = client.get(reverse("store:order_create"))

    assert response.status_code == 302
    assert response.url == reverse("store:cart_detail")


@pytest.mark.django_db
def test_book_list_pagination(client):
    for _ in range(6):
        BookFactory()

    response = client.get(reverse("store:book_list"))

    assert response.status_code == 200
    assert response.context["is_paginated"] is True
    assert response.context["paginator"].num_pages == 2


@pytest.mark.django_db
def test_cart_add_same_book_twice(client):
    book = BookFactory()

    client.get(reverse("store:cart_add", args=[book.id]))
    client.get(reverse("store:cart_add", args=[book.id]))

    cart = client.session.get("cart", {})
    assert cart[str(book.id)]["quantity"] == 2
