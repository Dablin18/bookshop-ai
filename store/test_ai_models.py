"""AI-assisted tests for the Category, Book, and Order models."""
from decimal import Decimal
import pytest
from django.db import IntegrityError, transaction
from store.factories import CategoryFactory, BookFactory, OrderFactory, OrderItemFactory

@pytest.mark.django_db
def test_category_name_and_slug_are_saved():
    # Generated with AI, reviewed and modified
    category = CategoryFactory(name="Science Fiction", slug="science-fiction")
    category.refresh_from_db()
    assert category.name == "Science Fiction"
    assert category.slug == "science-fiction"

@pytest.mark.django_db
def test_category_slug_must_be_unique():
    # Generated with AI, reviewed and modified
    CategoryFactory(slug="unique-slug")
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            CategoryFactory(slug="unique-slug")

@pytest.mark.django_db
def test_category_string_representation():
    # Generated with AI, reviewed and modified
    assert str(CategoryFactory(name="History")) == "History"

@pytest.mark.django_db
def test_book_string_representation():
    # Generated with AI, reviewed and modified
    assert str(BookFactory(title="The Hobbit")) == "The Hobbit"

@pytest.mark.django_db
def test_book_is_related_to_category():
    # Generated with AI, reviewed and modified
    book = BookFactory()
    assert book.category.books.filter(pk=book.pk).exists()

@pytest.mark.django_db
def test_book_price_keeps_decimal_precision():
    # Generated with AI, reviewed and modified
    book = BookFactory(price=Decimal("149.90"))
    book.refresh_from_db()
    assert book.price == Decimal("149.90")

@pytest.mark.django_db
def test_book_stock_accepts_zero():
    # Generated with AI, reviewed and modified
    assert BookFactory(stock=0).stock == 0

@pytest.mark.django_db
def test_order_default_status_is_pending():
    # Generated with AI, reviewed and modified
    assert OrderFactory().status == "pending"

@pytest.mark.django_db
def test_order_string_representation_contains_primary_key():
    # Generated with AI, reviewed and modified
    order = OrderFactory()
    assert str(order) == f"Замовлення #{order.pk}"

@pytest.mark.django_db
def test_order_total_cost_sums_all_items():
    # Generated with AI, reviewed and modified
    order = OrderFactory()
    OrderItemFactory(order=order, price=Decimal("125.50"), quantity=2)
    OrderItemFactory(order=order, price=Decimal("40.00"), quantity=1)
    assert order.get_total_cost() == Decimal("291.00")

@pytest.mark.django_db
def test_order_item_cost_multiplies_price_by_quantity():
    # Generated with AI, reviewed and modified
    item = OrderItemFactory(price=Decimal("19.99"), quantity=3)
    assert item.get_cost() == Decimal("59.97")

@pytest.mark.django_db
def test_book_cannot_be_deleted_when_order_item_references_it():
    # Generated with AI, reviewed and modified
    item = OrderItemFactory()
    with pytest.raises(IntegrityError):
        with transaction.atomic():
            item.book.delete()
