#!/usr/bin/env bash
# exit on error
set -o errexit

pip install -r requirements.txt

# Create a separate schema to avoid conflict with other projects using the same database
if [ -n "$DATABASE_URL" ]; then
  python -c "
import os
import psycopg2
try:
    conn = psycopg2.connect(os.environ.get('DATABASE_URL'))
    conn.autocommit = True
    with conn.cursor() as cur:
        cur.execute('CREATE SCHEMA IF NOT EXISTS apartment_schema;')
    print('Schema created successfully.')
except Exception as e:
    print(f'Error creating schema: {e}')
"
fi

python manage.py collectstatic --no-input
python manage.py migrate
