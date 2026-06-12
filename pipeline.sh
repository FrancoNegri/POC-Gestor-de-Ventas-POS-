#!/bin/bash
set -e

# --- Launch & Validation Pipeline ---
# This script cleans the environment, recreates the containers,
# populates the database and runs the tests.

export USER_UID=$(id -u)
export USER_GID=$(id -g)

echo "🚀 Starting cleanup & deploy pipeline..."

# 1. Deep cleanup
echo "🧹 Cleaning database and old volumes..."
docker-compose down -v --remove-orphans || true

# Remove all .db files and sqlite temp files
echo "🗑️ Removing database files..."
rm -f sales_manager.db sales_manager.db-journal sales_manager.db-shm sales_manager.db-wal || true

# 2. Rebuild and launch
echo "🐳 Rebuilding and starting containers..."
docker-compose up -d --build

# Wait for the container to be ready (not strictly required for the python scripts)
echo "⏳ Waiting for the service to be up..."
sleep 3

# 3. Data population (Seeding)
echo "🌱 Populating full database..."
docker-compose exec -T sales-manager env PYTHONPATH=. python seed_all.py

# 3.5 Order validation
echo "📊 Validating product order..."
docker-compose exec -T sales-manager env PYTHONPATH=. python scripts/validate_sorting.py

# 3.6 Price validation
echo "💰 Validating product prices..."
docker-compose exec -T sales-manager env PYTHONPATH=. python scripts/validate_prices.py

# 4. Validation (syntax and tests)
echo "🔍 Validating Python syntax..."
docker-compose exec -T sales-manager python -c "import sys; compile(open('app.py').read(), 'app.py', 'exec')"
docker-compose exec -T sales-manager bash -c "find src -name '*.py' -exec python -c \"compile(open('{}').read(), '{}', 'exec')\" \;"

echo "🧪 Running full test suite..."
docker-compose exec -T sales-manager env PYTHONPATH=. pytest

echo "✅ Pipeline completed successfully."
echo "🌐 The application is available at: http://localhost:8084"
