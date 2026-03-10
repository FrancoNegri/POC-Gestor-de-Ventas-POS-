# Especificaciones Técnicas - POC Gestor de Ventas

Este documento detalla las decisiones técnicas tomadas para el desarrollo del Prototipo de Concepto (POC) del Gestor de Ventas, basado en los requerimientos iniciales y la evolución hacia una arquitectura profesional.

## 1. Stack Tecnológico

| Componente | Tecnología | Razón de elección |
| :--- | :--- | :--- |
| **Lenguaje** | Python 3.12 | Sintaxis sencilla, alta legibilidad y gran ecosistema de librerías. |
| **Interfaz Web** | Streamlit | Permite crear UIs funcionales y estéticas usando solo Python. |
| **Base de Datos** | SQLite | Motor ligero, sin servidor, ideal para almacenamiento local persistente. |
| **ORM** | SQLAlchemy 2.0 | Gestión de modelos con tipado moderno y sintaxis `session.get()`. |
| **Contenerización** | Docker | Facilita el despliegue y asegura la consistencia del entorno. |

## 2. Arquitectura de Software

Se ha implementado una **Arquitectura en Capas** para separar responsabilidades y facilitar el testing:

1.  **Modelos (`src/models/`):** Definición de esquemas de datos y relaciones complejas (XOR para recetas anidadas).
2.  **Servicios (`src/services/`):** Lógica de negocio pura (cálculos recursivos de costos, gestión de cierres de mesa, snapshots históricos). Independientes de la UI.
3.  **Interfaz (`src/ui/`):** Módulos de Streamlit que inyectan la sesión de DB y delegan la lógica a los servicios.

## 3. Estándares de Diseño Técnico (UX/UI)

### 3.1 Manejo de Entradas Numéricas
- **Estándar:** Uso obligatorio de `st.number_input` para todos los campos numéricos (costos, cantidades, márgenes, rendimientos).
- **Razón:** Asegura que en dispositivos móviles y tablets se despliegue automáticamente el teclado numérico, mejorando la velocidad de carga y reduciendo errores de entrada.
- **Implementación:** Se prefiere el uso de `min_value=0.0` y `step=1.0` (o `0.01` según corresponda) para garantizar valores positivos y permitir decimales donde sea necesario.

### 3.2 Flujo de Creación de Recetas (Draft Pattern)
- **Decisión:** Los productos no se guardan parcialmente. Se utiliza un estado temporal en `st.session_state.draft_recipe`.
- **Razón:** Permite al usuario validar la composición y el costo proyectado antes de persistir datos en la DB, evitando "huérfanos" o ediciones constantes.

### 3.3 Categorización y Trazabilidad de Materia Prima
- **Decisión:** Los ingredientes incluyen obligatoriamente `category` y `location`.
- **Razón:** Facilita la gestión de depósitos ("Calle 11", "Heladera 1") y la organización de reportes de compra.

## 4. Integridad Histórica (Snapshots)

- **Decisión:** La tabla `Order` captura el nombre, precio y costo del producto al momento de cerrar la venta.
- **Razón:** Si un producto cambia de precio o nombre en el catálogo futuro, los reportes de ventas pasadas deben permanecer inalterados para auditoría y cálculo de ganancias reales.

## 5. Reglas de Negocio en Recetas

- **Recursividad:** El costo de un producto se calcula sumando sus ingredientes base + el costo de sus sub-recetas, dividido por su propio `yield_amount` (rendimiento).
- **Ciclos:** Se implementó una validación en el servicio de catálogo para prevenir dependencias circulares (ej: A usa B, B usa A).
- **Soft Delete:** Las entidades con historial (`Ingredient`, `Product`) usan una bandera `is_active` en lugar de borrado físico para preservar la integridad de los reportes.

## 6. Infraestructura y Despliegue

- **Docker-Compose:** Orquestación del servicio Streamlit exponiendo el puerto 8084.
- **Persistencia:** Volumen montado para `sales_manager.db` asegurando persistencia entre reinicios de contenedores.
- **Ambiente Virtual:** Uso de `venv` local para desarrollo y ejecución de scripts de mantenimiento (`seed_db.py`, `seed_recipes.py`).
