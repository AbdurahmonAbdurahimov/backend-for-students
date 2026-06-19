#!/bin/bash
set -e

echo "⏳  Waiting for PostgreSQL..."
until python -c "
import psycopg2, os
psycopg2.connect(
    host=os.environ.get('POSTGRES_HOST', 'db'),
    port=os.environ.get('POSTGRES_PORT', 5432),
    dbname=os.environ.get('POSTGRES_DB'),
    user=os.environ.get('POSTGRES_USER'),
    password=os.environ.get('POSTGRES_PASSWORD'),
)
" 2>/dev/null; do
  echo "   PostgreSQL not ready — retrying in 2s..."
  sleep 2
done
echo "✅  PostgreSQL is ready"

echo "🔄  Running Alembic migrations..."
alembic upgrade head

echo "🌱  Running seed..."
python -m app.seed.seed

echo "🚀  Starting FastAPI..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000 --workers 1
