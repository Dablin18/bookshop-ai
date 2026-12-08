# Bookshop — Django книжковий магазин

Навчальний вебзастосунок інтернет-магазину книг на Django.

## Можливості

- Каталог книг, детальна сторінка та фільтрація за ціною й категорією.
- Створення, редагування та видалення книг.
- Кошик на основі сесії та створення замовлень.
- Оплата через Stripe Checkout.
- Реєстрація користувачів і сторінка профілю.
- Асинхронні endpoints каталогу, деталей книги та категорій.
- Українська й англійська локалізації.

## Технології

Python, Django, PostgreSQL, Redis, Docker Compose, Stripe, pytest, pytest-django, pytest-cov, factory-boy.

## Запуск через Docker

1. Створіть власний локальний `.env` із необхідними змінними. Не додавайте секрети до Git.
2. Запустіть Docker Desktop.
3. Виконайте з кореня проєкту:

```bash
docker compose up -d --build
docker compose exec web python manage.py migrate
```

4. Відкрийте сайт:

`http://localhost:8002/books/`

Зупинка без видалення даних:

```bash
docker compose down
```

## Тестування

Запуск усіх тестів:

```bash
docker compose exec web pytest
```

Запуск AI-тестів моделей:

```bash
docker compose exec web pytest store/test_ai_models.py -v
```

Перевірка покриття моделей:

```bash
docker compose exec web pytest store/test_ai_models.py --cov=store.models --cov-report=term-missing
```

Створення HTML-звіту:

```bash
docker compose exec web pytest store/test_ai_models.py --cov=store.models --cov-report=html
```

Результат перевірки AI-тестів: 12 passed. Покриття `store/models.py` — 98%.

## Структура проєкту

- `bookshop/` — налаштування Django та маршрутизація.
- `store/` — каталог, кошик, замовлення, оплата, моделі й тести.
- `user_auth/` — реєстрація, авторизація та профіль.
- `locale/` — переклади.
- `compose.yaml`, `Dockerfile` — запуск у Docker.

## AI Usage

ChatGPT використовувався для покращення проєкту в таких напрямках:

- Code Review трьох складних views: `order_create`, `payment_success`, `async_category_books`.
- Генерація тестів для моделей `Category`, `Book`, `Order` та `OrderItem`.
- Створення docstrings для views.
- Оновлення документації проєкту.

AI-рекомендації перевірялися на відповідність наявному коду та моделям. Застосовані зміни перевірялися запуском тестів.

Промпти, використані під час роботи, наведені у файлі `AI_PROMPTS.md`. Результати Code Review, рекомендації AI та фінальний код наведені у файлі `AI_REVIEW.md`.
