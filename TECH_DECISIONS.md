# Especificaciones Técnicas - POC Gestor de Ventas

Este documento detalla las decisiones técnicas tomadas para el desarrollo del Prototipo de Concepto (POC) del Gestor de Ventas, basado en los requerimientos iniciales y la preferencia de evitar JavaScript.

## 1. Stack Tecnológico

| Componente | Tecnología | Razón de elección |
| :--- | :--- | :--- |
| **Lenguaje** | Python 3.12 | Sintaxis sencilla, alta legibilidad y gran ecosistema de librerías. |
| **Interfaz Web** | Streamlit | Permite crear UIs funcionales y estéticas usando solo Python. Ideal para prototipos rápidos sin necesidad de HTML/CSS/JS. |
| **Base de Datos** | SQLite | Reemplazo superior a Excel. Es un motor de base de datos ligero, sin servidor, que almacena todo en un solo archivo local. |
| **ORM / Gestión de Datos** | Pandas / SQLAlchemy | Facilidad para manipular tablas de datos y realizar cálculos de costos/recetas. |
| **Contenerización** | Docker | Facilita el despliegue y asegura la consistencia del entorno de ejecución. |

## 2. Arquitectura de Datos

La base de datos se modeló utilizando SQLAlchemy con las siguientes entidades:

1.  **Ingredient:** Almacena ingredientes base, su unidad de medida y costo unitario.
2.  **Product:** Productos finales para la venta con su precio.
3.  **Recipe:** Relación muchos-a-muchos entre Productos e Ingredientes con la cantidad necesaria.
4.  **Order:** Registra cada ítem pedido, vinculado a una mesa (0 para mostrador) y a una venta final.
5.  **Sale:** Cabecera de la transacción finalizada, con monto total y método de pago.

## 3. Decisiones de Interfaz (UX/UI)

- **Tablero de Control Unificado:** Se consolidó la carga de pedidos y la gestión de mesas en una sola pantalla para minimizar clics.
- **Formulario Fijo:** El formulario de carga de productos se mantiene visible y accesible sin necesidad de expandir menús.
- **Visualización en Grilla:** Las mesas activas se muestran como tarjetas visuales que facilitan el seguimiento de cuentas abiertas.

## 4. Infraestructura y Despliegue

- **Docker:** Se incluyó un `Dockerfile` y `docker-compose.yml` para correr la aplicación de forma aislada.
- **Persistencia:** La base de datos SQLite se monta como un volumen en el contenedor para asegurar que los datos no se pierdan al reiniciar el servicio.

## 5. Por qué no Excel
Se descartó Excel para garantizar la integridad referencial (especialmente entre productos e ingredientes) y permitir un escalado sencillo hacia bases de datos más robustas (como PostgreSQL) si el negocio lo requiere en el futuro.
