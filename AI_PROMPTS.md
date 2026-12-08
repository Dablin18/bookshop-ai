# AI Prompts

The following prompts were used with ChatGPT during the project improvement.

## 1. Code Review

1. "Review this Django order creation view. Identify transaction, concurrency, validation, and maintainability issues. Recommend the smallest safe changes based on the supplied models."
2. "Review this Stripe payment-success view. Check metadata validation, ownership, idempotency, stock updates, and ORM query efficiency."
3. "Review this asynchronous Django view. Check async ORM usage, missing-object handling, and related-object query efficiency."

## 2. Test Generation

4. "Generate pytest-django tests for Category: saved fields, string representation, and unique slug. Use the existing factory. Add the required comment to each test."
5. "Generate pytest-django tests for Book: string representation, category relationship, Decimal price persistence, and zero stock. Use BookFactory."
6. "Generate pytest-django tests for Order and OrderItem: default status, string representation, total cost, item cost, and PROTECT behavior. Use existing factories."

## 3. Documentation

7. "Add accurate concise docstrings to every view class, view method, and function in store/views.py without changing routes or business logic."
8. "Add accurate concise docstrings to all view functions in user_auth/views.py without changing their behavior."
9. "Create a README based on the supplied Django project files. Include features, technologies, Docker setup, testing, project structure, and an AI Usage section."

## 4. Testing and Validation

10. "Run the generated model tests and identify any failures."
11. "Measure test coverage for store.models and verify that it is at least 60%."
12. "Review the proposed code changes and identify any regressions or security concerns."
