#!/bin/sh
# Container entry point: create the SQLite tables, seed demo data, then serve on port 8000.
set -e
mkdir -p "${AUBEVENTS_DATA:-/data}"
# One secret per container start, shared by all gunicorn workers.
export DJANGO_SECRET_KEY="${DJANGO_SECRET_KEY:-$(python -c 'import secrets; print(secrets.token_urlsafe(48))')}"
export JWT_SECRET="${JWT_SECRET:-$(python -c 'import secrets; print(secrets.token_urlsafe(48))')}"
python -m database.createDatabase
python manage.py migrate --noinput
python docker/seed_demo.py
exec gunicorn backend.wsgi:application --bind 0.0.0.0:8000 --workers 2 --threads 2 --timeout 60 --access-logfile -
