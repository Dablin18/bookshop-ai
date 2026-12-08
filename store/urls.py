
from django.urls import path
from . import views

app_name = 'store'

urlpatterns = [
    path('books/', views.BookListView.as_view(), name='book_list'),
    path('books/add/', views.BookCreateView.as_view(), name='book_create'),
    path('books/<int:pk>/', views.BookDetailView.as_view(), name='book_detail'),
    path('books/<int:pk>/edit/', views.BookUpdateView.as_view(), name='book_update'),
    path('books/<int:pk>/delete/', views.BookDeleteView.as_view(), name='book_delete'),

    path('books/async/', views.async_book_list, name='async_book_list'),
    path('books/async/<int:pk>/', views.async_book_detail, name='async_book_detail'),
    path('categories/<int:category_id>/books/async/', views.async_category_books, name='async_category_books'),

    path('cart/', views.cart_detail, name='cart_detail'),
    path('cart/add/<int:book_id>/', views.cart_add, name='cart_add'),
    path('cart/remove/<int:book_id>/', views.cart_remove, name='cart_remove'),

    path('order/create/', views.order_create, name='order_create'),

    path('payment/success/', views.payment_success, name='payment_success'),
    path(
        'payment/cancel/<int:order_id>/',
        views.payment_cancel,
        name='payment_cancel'
    ),
]
