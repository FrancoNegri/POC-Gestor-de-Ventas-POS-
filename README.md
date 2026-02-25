# POC Gestor de Ventas - Python & Streamlit

Este es un Prototipo de Concepto (POC) para un sistema gestor de ventas, diseñado para evitar el uso de JavaScript y Excel, utilizando un stack moderno basado en Python.

## Características Principales

- **Tablero de Punto de Venta (POS):** Carga rápida de productos por mesa (o mostrador).
- **Gestión de Mesas:** Control visual de cuentas abiertas en tiempo real.
- **Recetas y Costos:** Cálculo automático de costos de producción basado en ingredientes.
- **Métodos de Pago:** Registro de transacciones con múltiples medios (Efectivo, Tarjeta, QR, Transferencia).
- **Historial de Ventas:** Visualización detallada de cada transacción finalizada.
- **Base de Datos SQLite:** Almacenamiento local persistente y confiable.

## Requisitos Previos

- Python 3.12 o superior
- Docker y Docker Compose (opcional, para despliegue en contenedor)

## Instalación y Ejecución Local

1.  **Crear un entorno virtual:**
    ```bash
    python3 -m venv venv
    source venv/bin/activate  # En Linux/macOS
    ```

2.  **Instalar dependencias:**
    ```bash
    pip install -r requirements.txt
    ```

3.  **Correr la aplicación:**
    ```bash
    streamlit run app.py --server.port 8084
    ```

## Ejecución con Docker

Para correr la aplicación de forma aislada sin instalar dependencias locales:

```bash
docker-compose up -d --build
```

La aplicación estará disponible en `http://localhost:8084`.

## Estructura del Proyecto

- `app.py`: Interfaz de usuario y lógica de negocio (Streamlit).
- `database.py`: Definición de modelos y gestión de la base de datos (SQLAlchemy).
- `TECH_DECISIONS.md`: Documentación técnica detallada.
- `requirements.txt`: Librerías necesarias.
- `Dockerfile` & `docker-compose.yml`: Archivos de configuración de infraestructura.

## Documentación de Funciones Internas

### `database.py`
- `Ingredient`: Clase que representa ingredientes base con su costo unitario.
- `Product`: Clase para productos de venta final con su precio.
- `Recipe`: Tabla intermedia para definir la composición de productos (ingredientes/cantidades).
- `Order`: Registro de ítems de pedido vinculados a mesas y ventas.
- `Sale`: Cabecera de transacción con monto total y método de pago.
- `init_db()`: Inicializa el archivo SQLite y crea las tablas necesarias.

### `app.py`
- `main()`: Orquestador principal de la interfaz, gestiona la navegación y renderiza los módulos de POS, Productos, Ingredientes e Historial.
