#!/bin/sh
set -e

echo "Waiting for PostgreSQL..."

python -c "
import os
import time
import psycopg

deadline = time.time() + 60

while True:
    try:
        conn = psycopg.connect(
            host=os.environ['DB_HOST'],
            port=os.environ.get('DB_PORT', '5432'),
            dbname=os.environ['DB_NAME'],
            user=os.environ['DB_USER'],
            password=os.environ['DB_PASSWORD'],
            connect_timeout=3,
        )
        conn.close()
        break
    except psycopg.OperationalError:
        if time.time() >= deadline:
            raise
        time.sleep(2)
"

echo "Applying migrations..."
python manage.py migrate --noinput

echo "Collecting static files..."
python manage.py collectstatic --noinput

echo "Starting Django..."
exec python manage.py runserver 0.0.0.0:8000
