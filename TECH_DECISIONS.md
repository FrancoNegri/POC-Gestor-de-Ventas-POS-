# Especificaciones Técnicas - POC Gestor de Ventas

Este documento detalla las decisiones técnicas tomadas para el desarrollo del POC, incluyendo la migración hacia una arquitectura más escalable y amigable con dispositivos móviles.

## 1. Stack Tecnológico

| Componente | Tecnología | Razón de elección |
| :--- | :--- | :--- |
| **Lenguaje** | Python 3.12 | Sintaxis sencilla, alta legibilidad y gran ecosistema de librerías. |
| **Interfaz Web** | Streamlit | Permite crear UIs funcionales y estéticas usando solo Python. |
| **Base de Datos** | SQLite | Motor ligero, sin servidor, ideal para almacenamiento local persistente. |
| **ORM** | SQLAlchemy 2.0 | Gestión de modelos con tipado moderno y sintaxis `session.get()`. |
| **Contenerización** | Docker | Facilita el despliegue y asegura la consistencia del entorno. |

## 2. Arquitectura de Software (Capas)

1.  **Modelos (`src/models/`):** Esquemas de datos. Se agregó el modelo `Config` para persistencia de parámetros globales.
2.  **Servicios (`src/services/`):** 
    *   `CatalogService`: Cálculos recursivos, prevención de ciclos y lógica de redondeo.
    *   `ConfigService`: Abstracción para leer/escribir configuraciones en DB con fallbacks a variables de entorno.
    *   `SalesService`: Gestión de transacciones y snapshots.
3.  **Interfaz (`src/ui/`):** Módulos desacoplados que consumen servicios.

## 3. Estándares de Diseño Técnico (UX/UI)

### 3.1 Navegación Basada en Páginas (Deep Linking)
- **Decisión:** Se eliminaron los `st.dialog` (modales) para el detalle de recetas e ingredientes, reemplazándolos por vistas de página completa controladas por `st.query_params` (`p_id`, `i_id`).
- **Razón:** Mejora drásticamente la usabilidad en celulares, permite usar el botón "Atrás" del navegador y evita problemas de overflow en diálogos complejos.

### 3.2 Estrategia de Redondeo (MROUND)
- **Decisión:** Implementación de lógica `math.floor(x/100 + 0.5) * 100`.
- **Razón:** Alineación con el comportamiento de `MROUND(x, 100)` de Excel para mantener consistencia con los procesos contables previos del cliente.

### 3.3 Manejo de Entradas Numéricas (Touch-First)
- **Estándar:** Uso de `st.number_input` en todos los campos financieros para disparar teclados numéricos en tablets.

### 3.4 Descuento Extra Global en POS
- **Decisión:** Se permite aplicar un descuento percentual extra (valor entero) al momento de cerrar una venta.
- **Lógica:** Este descuento se suma al descuento por efectivo (si corresponde) antes de calcular el total final y generar los snapshots de precio.
- **Razón:** Proporciona flexibilidad al operador para aplicar promociones puntuales o cortesías sin alterar el catálogo de precios base.

### 3.5 Diseño Responsivo Sin Tablas (Tablet/Mobile)
- **Decisión:** Reemplazo de estructuras tipo tabla (encabezados y múltiples columnas) por un diseño de "List Items" o "Cards" simplificados.
- **Razón:** Las tablas con más de 3 columnas no escalan bien en pantallas pequeñas (se amontonan o requieren scroll horizontal). El nuevo diseño prioriza el Nombre del ítem en negrita y utiliza subtítulos (`st.caption`) para metadatos como costos y unidades, dejando un único botón de acción al final de cada fila.
- **Beneficio:** Mayor legibilidad, mayor facilidad de toque (touch target) y consistencia visual con el tablero de Punto de Venta (POS).

## 4. Lógica de Costeo y Seeding

### 4.1 Modelo de Entidad Híbrida (Sub-recetas)
- **Decisión:** Ciertos productos (ej: Masa Madre) se cargan simultáneamente como `Product` (con receta) e `Ingredient` (con costo fijo).
- **Precedencia:** El servicio de catálogo prioriza el cálculo dinámico de la receta. Si no hay ítems en la receta, utiliza el costo fijo del ingrediente. Esto permite flexibilidad en la carga de datos masiva.

### 4.2 Fórmula de Precio Final
- **Fórmula:** `(Costo MP * (1 + Labor + Merma)) * Margen`.
- **Decisión:** La labor y la merma se tratan como porcentajes adicionales sobre la materia prima antes de aplicar el multiplicador de ganancia.

### 4.3 Visibilidad y Edición de Rendimiento
- **Decisión:** En la vista de detalle de productos y recetas, se muestra explícitamente el Rendimiento y el Costo Total de la Receta. Además, se permite editar el rendimiento y su unidad directamente desde el panel de parámetros.
- **Razón:** Clarifica cómo el costo de los ingredientes se traduce al costo unitario del producto, especialmente en preparaciones por lotes (ej: una receta que rinde 50 medialunas).

## 5. Integridad y Seguridad

- **Snapshots:** La tabla `Order` congela `product_name`, `unit_price` y `unit_cost` al cerrar la venta para asegurar reportes históricos inmutables.
- **UI: Bold Prices:** Para mejorar la visibilidad en el listado de productos del catálogo, los precios sugeridos de venta se mostrarán en negrita (**$0.00**).
- **Validación de Ciclos:** DFS (Depth-First Search) en el catálogo para evitar que un producto se use a sí mismo como ingrediente.
- **Configuración Dinámica:** El descuento por efectivo no es `hardcoded`, se consulta en cada transacción permitiendo cambios de política sin reinicio de servicio.
