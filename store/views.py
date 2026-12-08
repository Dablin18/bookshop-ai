
import stripe

from django.contrib.auth.mixins import LoginRequiredMixin
from asgiref.sync import sync_to_async
from django.http import HttpResponseNotFound
from django.conf import settings
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.mail import send_mail
from django.db import transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse, reverse_lazy
from django.views.decorators.http import require_GET
from django.views.generic import (
    ListView,
    DetailView,
    CreateView,
    UpdateView,
    DeleteView,
)

from .models import Book, Category, Order, OrderItem
from .cart import Cart


class BookListView(ListView):
    """Display the book catalogue with filtering and pagination."""
    model = Book
    template_name = 'store/book_list.html'
    context_object_name = 'books'
    paginate_by = 5

    def get_queryset(self):
        """Return books filtered by the requested price range and category."""
        queryset = Book.objects.all().order_by('id')

        min_price = self.request.GET.get('min_price')
        max_price = self.request.GET.get('max_price')
        category_id = self.request.GET.get('category')

        if min_price:
            queryset = queryset.filter(price__gte=min_price)

        if max_price:
            queryset = queryset.filter(price__lte=max_price)

        if category_id:
            queryset = queryset.filter(category_id=category_id)

        return queryset

    def get_context_data(self, **kwargs):
        """Add available categories to the catalogue context."""
        context = super().get_context_data(**kwargs)
        context['categories'] = Category.objects.all()
        return context


class BookDetailView(DetailView):
    """Display the details of one book."""
    model = Book
    template_name = 'store/book_detail.html'
    context_object_name = 'book'

class BookCreateView(LoginRequiredMixin, CreateView):
    """Create a book using the shared book form."""
    model = Book
    template_name = 'store/book_form.html'
    fields = [
        'title',
        'author',
        'price',
        'description',
        'stock',
        'category',
    ]
    success_url = reverse_lazy('store:book_list')

class BookUpdateView(LoginRequiredMixin, UpdateView):
    """Update an existing book using the shared book form."""
    model = Book
    template_name = 'store/book_form.html'
    fields = [
        'title',
        'author',
        'price',
        'description',
        'stock',
        'category',
    ]
    success_url = reverse_lazy('store:book_list')

class BookDeleteView(LoginRequiredMixin, DeleteView):
    """Confirm and delete an existing book."""
    model = Book
    template_name = 'store/book_confirm_delete.html'
    context_object_name = 'book'
    success_url = reverse_lazy('store:book_list')


def cart_detail(request):
    """Render the current session cart."""
    cart = Cart(request)
    return render(request, 'store/cart_detail.html', {'cart': cart})


def cart_add(request, book_id):
    """Add a book to the current session cart."""
    cart = Cart(request)
    book = get_object_or_404(Book, id=book_id)
    cart.add(book=book)
    return redirect('store:cart_detail')


def cart_remove(request, book_id):
    """Remove a book from the current session cart."""
    cart = Cart(request)
    book = get_object_or_404(Book, id=book_id)
    cart.remove(book)
    return redirect('store:cart_detail')


@login_required
def order_create(request):
    """Create an order from the cart and start Stripe Checkout."""
    cart = Cart(request)

    if len(cart) == 0:
        messages.error(request, 'Your cart is empty.')
        return redirect('store:cart_detail')

    if request.method == 'POST':
        email = request.POST.get('email', '').strip()
        address = request.POST.get('address', '').strip()

        if not email or not address:
            messages.error(request, 'Please fill in all fields.')
            return render(
                request,
                'store/order_create.html',
                {'cart': cart}
            )

        cart_items = list(cart)
        book_ids = [item['book'].id for item in cart_items]
        order = None

        try:
            with transaction.atomic():
                books = Book.objects.select_for_update().filter(
                    id__in=book_ids
                ).order_by('id')

                books_by_id = {book.id: book for book in books}

                for item in cart_items:
                    book = books_by_id.get(item['book'].id)

                    if book is None or book.stock < item['quantity']:
                        messages.error(
                            request,
                            f'Not enough stock for {item["book"].title}.'
                        )
                        return render(
                            request,
                            'store/order_create.html',
                            {'cart': cart}
                        )

                order = Order.objects.create(
                    user=request.user,
                    email=email,
                    address=address,
                )

                for item in cart_items:
                    book = books_by_id[item['book'].id]

                    OrderItem.objects.create(
                        order=order,
                        book=book,
                        price=book.price,
                        quantity=item['quantity'],
                    )

            # Send an email immediately after creating the order.
            email_lines = [
                f'Hello, {request.user.username}!',
                '',
                f'Your order #{order.id} has been created.',
                'Payment status: Pending.',
                '',
                'Order details:',
            ]

            for item in order.items.select_related('book').all():
                email_lines.append(
                    f'{item.book.title} x {item.quantity} '
                    f'— {item.get_cost():.2f} UAH'
                )

            email_lines.extend([
                '',
                f'Total: {order.get_total_cost():.2f} UAH',
                f'Delivery address: {order.address}',
                '',
                'Please complete the payment on the checkout page.',
                'Thank you for shopping with Bookshop!',
            ])

            try:
                send_mail(
                    subject=f'Bookshop - Order #{order.id} created',
                    message='\n'.join(email_lines),
                    from_email=settings.DEFAULT_FROM_EMAIL,
                    recipient_list=[order.email],
                    fail_silently=False,
                )
                print(f'ORDER CREATION EMAIL SENT: {order.email}')

            except Exception as email_error:
                # Email failure must not prevent the customer from paying.
                print(f'EMAIL ERROR: {email_error}')
                messages.warning(
                    request,
                    'Order created, but the confirmation email could not be sent.'
                )

            stripe.api_key = settings.STRIPE_SECRET_KEY

            if not stripe.api_key:
                raise ValueError('Stripe secret key is not configured.')

            line_items = []

            for item in order.items.all():
                line_items.append({
                    'price_data': {
                        'currency': 'uah',
                        'product_data': {
                            'name': item.book.title,
                        },
                        'unit_amount': int(item.price * 100),
                    },
                    'quantity': item.quantity,
                })

            checkout_session = stripe.checkout.Session.create(
                line_items=line_items,
                mode='payment',
                client_reference_id=str(order.id),
                metadata={'order_id': str(order.id)},
                success_url=(
                    request.build_absolute_uri(
                        reverse('store:payment_success')
                    )
                    + '?session_id={CHECKOUT_SESSION_ID}'
                ),
                cancel_url=request.build_absolute_uri(
                    reverse(
                        'store:payment_cancel',
                        kwargs={'order_id': order.id}
                    )
                ),
            )

            order.stripe_session_id = checkout_session.id
            order.save(update_fields=['stripe_session_id'])

            return redirect(checkout_session.url)

        except stripe.StripeError as error:
            print(f'STRIPE ERROR: {error}')

            if order is not None:
                order.status = 'cancelled'
                order.save(update_fields=['status'])

            messages.error(
                request,
                f'Stripe payment error: {error}'
            )
            return redirect('store:cart_detail')

        except Exception as error:
            print(f'ORDER ERROR: {error}')

            if order is not None:
                order.status = 'cancelled'
                order.save(update_fields=['status'])

            messages.error(
                request,
                'An error occurred while creating the order.'
            )
            return redirect('store:cart_detail')

    return render(request, 'store/order_create.html', {'cart': cart})


@login_required
@require_GET
def payment_success(request):
    """Verify a Stripe session and mark its order as paid once."""
    session_id = request.GET.get('session_id')

    if not session_id:
        messages.error(request, 'Payment session was not found.')
        return redirect('store:book_list')

    stripe.api_key = settings.STRIPE_SECRET_KEY

    try:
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

        if checkout_session.payment_status != 'paid':
            messages.warning(request, 'Payment has not been completed.')
            return redirect('store:book_list')

        with transaction.atomic():
            order = Order.objects.select_for_update().get(pk=order.pk)

            if order.status == 'pending':
                for item in order.items.select_related('book').all():
                    book = Book.objects.select_for_update().get(
                        pk=item.book_id
                    )

                    if book.stock < item.quantity:
                        messages.error(
                            request,
                            f'Not enough stock for {book.title}.'
                        )
                        return redirect('store:book_list')

                    book.stock -= item.quantity
                    book.save(update_fields=['stock'])

                order.status = 'paid'
                order.save(update_fields=['status'])

        cart = Cart(request)
        cart.clear()

        messages.success(request, 'Payment successful! Thank you.')

        return render(
            request,
            'store/payment_success.html',
            {'order': order}
        )

    except stripe.StripeError as error:
        print(f'STRIPE VERIFICATION ERROR: {error}')
        messages.error(request, 'Could not verify Stripe payment.')
        return redirect('store:book_list')

    except (KeyError, TypeError) as error:
        print(f'STRIPE SESSION DATA ERROR: {error}')
        messages.error(request, 'Invalid payment session data.')
        return redirect('store:book_list')


@login_required
def payment_cancel(request, order_id):
    """Cancel the current user’s pending order."""
    order = get_object_or_404(
        Order,
        id=order_id,
        user=request.user,
    )

    if order.status == 'pending':
        order.status = 'cancelled'
        order.save(update_fields=['status'])

    messages.warning(request, 'Payment was cancelled.')

    return render(
        request,
        'store/payment_cancel.html',
        {'order': order}
    )



async def async_book_list(request):
    """Asynchronously load and render the book catalogue."""
    books = []

    async for book in Book.objects.select_related('category').order_by('id'):
        books.append(book)

    return await sync_to_async(render, thread_sensitive=True)(
        request,
        'store/book_list.html',
        {'books': books}
    )


async def async_book_detail(request, pk):
    """Asynchronously retrieve and render a book or return HTTP 404."""
    try:
        book = await Book.objects.select_related('category').aget(pk=pk)
    except Book.DoesNotExist:
        return HttpResponseNotFound('Book not found.')

    return await sync_to_async(render, thread_sensitive=True)(
        request,
        'store/book_detail.html',
        {'book': book}
    )


async def async_category_books(request, category_id):
    """Asynchronously retrieve a category and render its books or return HTTP 404."""
    try:
        category = await Category.objects.aget(pk=category_id)
    except Category.DoesNotExist:
        return HttpResponseNotFound('Category not found.')

    books = []

    async for book in Book.objects.filter(category=category).select_related('category'):
        books.append(book)

    return await sync_to_async(render, thread_sensitive=True)(
        request,
        'store/book_list.html',
        {
            'books': books,
            'selected_category': category
        }
    )
