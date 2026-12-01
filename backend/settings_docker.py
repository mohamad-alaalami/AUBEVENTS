"""Settings for the single-container Docker image: everything local, nothing to configure.

backend.settings switches Django to MySQL whenever DATABASE_URL is set, but the SQLModel layer
(database/database.py) needs DATABASE_URL. Here both use local SQLite files in AUBEVENTS_DATA.
Secrets default to random values; docker/start.sh generates them once per container start.
"""
import os
import secrets

DATA_DIR = os.environ.setdefault("AUBEVENTS_DATA", "/data")
os.environ.setdefault("DATABASE_URL", f"sqlite:///{DATA_DIR}/aubevents.db")
os.environ.setdefault("DJANGO_SECRET_KEY", secrets.token_urlsafe(48))
os.environ.setdefault("JWT_SECRET", secrets.token_urlsafe(48))
os.environ.setdefault("DEBUG", "False")

from backend.settings import *  # noqa: E402,F401,F403

DATABASES = {
    "default": {
        "ENGINE": "django.db.backends.sqlite3",
        "NAME": os.path.join(DATA_DIR, "django.sqlite3"),
    }
}
ALLOWED_HOSTS = ["*"]

# This image is meant to be embedded as a live demo (for example inside a LiveFolio portfolio page),
# so drop Django's X-Frame-Options: DENY header, which would stop the app showing inside a frame.
MIDDLEWARE = [m for m in MIDDLEWARE if m != "django.middleware.clickjacking.XFrameOptionsMiddleware"]
