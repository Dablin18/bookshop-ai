# AI Code Review

## Reviewed views

The review covers `order_create`, `payment_success`, and `async_category_books` in `store/views.py`.

## 1. order_create

### Original code (excerpt)

```python
with transaction.atomic():
    books = Book.objects.select_for_update().filter(
        id__in=book_ids
    ).order_by('id')
    books_by_id = {book.id: book for book in books}
    # Validate stock and create Order / OrderItem records.
```

### AI recommendations

- Keep stock checks and order writes in one atomic transaction.
- Lock selected book rows to reduce concurrent overselling during order creation.
- Keep email and Stripe network calls outside the transaction.
- Do not mark an order paid before payment confirmation.

### Applied changes

The existing transaction, row locks, and pending-payment lifecycle were retained. A docstring was added. A larger payment-flow redesign was not introduced because it would require separate integration testing.

### Final code (excerpt)

```python
@login_required
def order_create(request):
    """Create an order from the cart and start Stripe Checkout."""

    # ...

    with transaction.atomic():
        books = Book.objects.select_for_update().filter(
            id__in=book_ids
        ).order_by('id')

        books_by_id = {book.id: book for book in books}

        # Validate stock and create Order / OrderItem records.

    # Email and Stripe operations are performed outside the transaction.
```

## 2. payment_success

### Original code (excerpt)

```python
checkout_session = stripe.checkout.Session.retrieve(session_id)
order_id = checkout_session.metadata['order_id']
```

### AI recommendations

- Treat Stripe metadata as external input and validate it before use.
- Preserve the user ownership and stored session ID checks.
- Keep stock updates in a transaction and only process pending orders.
- Fetch each related book with `select_related` to avoid an additional query per item.

### Applied changes

Metadata is now read with `.get()` and missing metadata produces a controlled redirect. The ownership/session checks and pending-status guard remain. The order-item query now uses `select_related('book')`.

### Final code (excerpt)

```python
checkout_session = stripe.checkout.Session.retrieve(session_id)
order_id = (checkout_session.metadata or {}).get('order_id')

if not order_id:
    messages.error(request, 'Invalid payment session data.')
    return redirect('store:book_list')

order = get_object_or_404(
    Order,
    id=order_id,
    user=request.user,
    stripe_session_id=session_id,
)

# ...

with transaction.atomic():
    order = Order.objects.select_for_update().get(pk=order.pk)

    if order.status == 'pending':
        for item in order.items.select_related('book').all():
            book = Book.objects.select_for_update().get(pk=item.book_id)

            # Validate stock and update inventory.

        order.status = 'paid'
        order.save(update_fields=['status'])
```

## 3. async_category_books

### Original code (excerpt)

```python
async for book in Book.objects.filter(category=category).select_related('category'):
    books.append(book)
```

### AI recommendations

- Keep ORM evaluation asynchronous in the async view.
- Use `select_related` for the category foreign key.
- Return a clear 404 response for a missing category.

### Applied changes

The asynchronous `aget` and `async for` pattern, related-object optimization, and explicit 404 response were retained. A docstring was added.

### Final code

```python
async def async_category_books(request, category_id):
    """Asynchronously retrieve a category and render its books or return HTTP 404."""

    try:
        category = await Category.objects.aget(pk=category_id)
    except Category.DoesNotExist:
        return HttpResponseNotFound('Category not found.')

    books = []

    async for book in Book.objects.filter(
        category=category
    ).select_related('category'):
        books.append(book)

    return await sync_to_async(render)(
        request,
        'store/category_books.html',
        {
            'category': category,
            'books': books,
        }
    )
```

## Conclusion

Only targeted, low-risk changes were applied: defensive Stripe metadata handling, a related-object query optimization, and docstrings. Existing routes and the project architecture were preserved.