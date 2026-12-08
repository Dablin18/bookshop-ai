
import sqlite3
from pathlib import Path

from django.conf import settings
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from store.models import Book, Category


class Command(BaseCommand):
    help = "Import books and categories from SQLite"

    @transaction.atomic
    def handle(self, *args, **options):
        sqlite_path = Path(settings.BASE_DIR) / "db.sqlite3"

        if not sqlite_path.exists():
            raise CommandError(f"SQLite database not found: {sqlite_path}")

        connection = sqlite3.connect(sqlite_path)
        connection.row_factory = sqlite3.Row

        try:
            categories = connection.execute(
                "SELECT id, name, slug FROM store_category"
            ).fetchall()

            books = connection.execute(
                """
                SELECT id, title, author, price, description, stock, category_id
                FROM store_book
                """
            ).fetchall()

            category_map = {}

            for row in categories:
                category, _ = Category.objects.update_or_create(
                    slug=row["slug"],
                    defaults={"name": row["name"]},
                )
                category_map[row["id"]] = category

            for row in books:
                category = category_map.get(row["category_id"])

                if category is None:
                    raise CommandError(
                        f"Category for book id={row['id']} was not found."
                    )

                Book.objects.update_or_create(
                    title=row["title"],
                    author=row["author"],
                    defaults={
                        "price": row["price"],
                        "description": row["description"],
                        "stock": row["stock"],
                        "category": category,
                    },
                )

            self.stdout.write(
                self.style.SUCCESS(
                    f"Import finished: {len(categories)} categories, "
                    f"{len(books)} books."
                )
            )
        finally:
            connection.close()
