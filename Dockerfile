# Single-container image: React front end + Django API + local SQLite.
# Needs no external database, no email server and no secrets, so it can run as a self-contained
# live demo (for example on LiveFolio). Runs as a non-root user and needs no Linux capabilities.

# ---- 1. Build the React front end (Vite outputs /static/ asset paths in production mode)
FROM node:20-alpine AS frontend
WORKDIR /app/frontend
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/ ./
RUN NODE_ENV=production npm run build

# ---- 2. Django API that also serves the built front end (whitenoise)
FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    DJANGO_SETTINGS_MODULE=backend.settings_docker \
    AUBEVENTS_DATA=/data \
    DATABASE_URL=sqlite:////data/aubevents.db
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
COPY --from=frontend /app/frontend/dist ./frontend/dist
RUN python manage.py collectstatic --noinput \
    && useradd --uid 10001 --create-home app \
    && mkdir -p /data && chown -R app:app /data /app
USER 10001
EXPOSE 8000
CMD ["sh", "docker/start.sh"]
