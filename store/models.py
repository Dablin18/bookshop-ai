
from django.conf import settings
from django.db import models
from django.utils.translation import gettext_lazy as _


class Category(models.Model):
    name = models.CharField(
        _('Назва'),
        max_length=100
    )
    slug = models.SlugField(
        _('URL-ідентифікатор'),
        unique=True
    )

    class Meta:
        verbose_name = _('Категорія')
        verbose_name_plural = _('Категорії')

    def __str__(self):
        return self.name


class Book(models.Model):
    title = models.CharField(
        _('Назва книги'),
        max_length=200
    )
    author = models.CharField(
        _('Автор'),
        max_length=200
    )
    price = models.DecimalField(
        _('Ціна'),
        max_digits=10,
        decimal_places=2
    )
    description = models.TextField(
        _('Опис')
    )
    stock = models.PositiveIntegerField(
        _('Кількість на складі')
    )

    category = models.ForeignKey(
        Category,
        on_delete=models.CASCADE,
        related_name='books',
        verbose_name=_('Категорія')
    )

    class Meta:
        verbose_name = _('Книга')
        verbose_name_plural = _('Книги')

    def __str__(self):
        return self.title


class Order(models.Model):
    STATUS_CHOICES = [
        ('pending', _('Очікує оплати')),
        ('paid', _('Оплачено')),
        ('cancelled', _('Скасовано')),
    ]

    user = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name='orders',
        verbose_name=_('Користувач')
    )
    email = models.EmailField(
        _('Електронна пошта')
    )
    address = models.CharField(
        _('Адреса доставки'),
        max_length=255
    )
    created_at = models.DateTimeField(
        _('Дата створення'),
        auto_now_add=True
    )
    status = models.CharField(
        _('Статус'),
        max_length=20,
        choices=STATUS_CHOICES,
        default='pending'
    )
    stripe_session_id = models.CharField(
        _('Ідентифікатор платіжної сесії Stripe'),
        max_length=255,
        blank=True
    )

    class Meta:
        verbose_name = _('Замовлення')
        verbose_name_plural = _('Замовлення')

    def __str__(self):
        return f'{_("Замовлення")} #{self.id}'

    def get_total_cost(self):
        return sum(item.get_cost() for item in self.items.all())


class OrderItem(models.Model):
    order = models.ForeignKey(
        Order,
        on_delete=models.CASCADE,
        related_name='items',
        verbose_name=_('Замовлення')
    )
    book = models.ForeignKey(
        Book,
        on_delete=models.PROTECT,
        related_name='order_items',
        verbose_name=_('Книга')
    )
    price = models.DecimalField(
        _('Ціна на момент замовлення'),
        max_digits=10,
        decimal_places=2
    )
    quantity = models.PositiveIntegerField(
        _('Кількість'),
        default=1
    )

    class Meta:
        verbose_name = _('Позиція замовлення')
        verbose_name_plural = _('Позиції замовлення')

    def __str__(self):
        return self.book.title

    def get_cost(self):
        return self.price * self.quantity
