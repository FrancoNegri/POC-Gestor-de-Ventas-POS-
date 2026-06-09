#!/bin/bash
set -e

# --- Pipeline de Lanzamiento y Validación ---
# Este script limpia el entorno, recrea los contenedores,
# popula la base de datos y corre los tests.

export USER_UID=$(id -u)
export USER_GID=$(id -g)

echo "🚀 Iniciando pipeline de limpieza y despliegue..."

# 1. Limpieza profunda
echo "🧹 Limpiando base de datos y volúmenes antiguos..."
docker-compose down -v --remove-orphans || true

# Eliminar todos los archivos .db y temporales de sqlite
echo "🗑️ Eliminando archivos de base de datos..."
rm -f sales_manager.db sales_manager.db-journal sales_manager.db-shm sales_manager.db-wal || true

# 2. Reconstrucción y Lanzamiento
echo "🐳 Reconstruyendo y levantando contenedores..."
docker-compose up -d --build

# Esperar a que el contenedor esté listo (aunque no es estrictamente necesario para los scripts de python)
echo "⏳ Esperando a que el servicio esté activo..."
sleep 3

# 3. Población de datos (Seeding)
echo "🌱 Populando base de datos completa..."
docker-compose exec -T sales-manager env PYTHONPATH=. python seed_all.py

# 3.5 Validación de Orden
echo "📊 Validando orden de productos..."
docker-compose exec -T sales-manager env PYTHONPATH=. python scripts/validate_sorting.py

# 3.6 Validación de Precios
echo "💰 Validando precios de productos..."
docker-compose exec -T sales-manager env PYTHONPATH=. python scripts/validate_prices.py

# 4. Validación (Sintaxis y Tests)
echo "🔍 Validando sintaxis de Python..."
docker-compose exec -T sales-manager python -c "import sys; compile(open('app.py').read(), 'app.py', 'exec')"
docker-compose exec -T sales-manager bash -c "find src -name '*.py' -exec python -c \"compile(open('{}').read(), '{}', 'exec')\" \;"

echo "🧪 Ejecutando suite de pruebas completa..."
docker-compose exec -T sales-manager env PYTHONPATH=. pytest

echo "✅ Pipeline completado con éxito."
echo "🌐 La aplicación está disponible en: http://localhost:8084"
