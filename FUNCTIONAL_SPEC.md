# Especificación Funcional - Panadería Sales Manager

Este documento sirve como la **Única Fuente de Verdad (SSoT)** para el funcionamiento del sistema.

## 1. Módulos del Sistema

### 1.1 Punto de Venta (POS / Tablero de Control)
- **Gestión de Pedidos:** 
    - Carga de productos por mesa (Mesa 0 = Mostrador).
    - **Edición:** Posibilidad de eliminar ítems de una cuenta abierta antes del cierre.
- **Cierre de Venta y Descuentos:**
    - **Descuento por Efectivo:** Aplicación automática de un descuento global (configurable en el panel de configuración) si el pago es en efectivo.
    - **Visibilidad en POS:** El sistema muestra el desglose (Subtotal, Descuento, Total) antes de confirmar el pago.
    - Métodos de pago: Efectivo, Tarjeta, Transferencia, QR.
- **Correcciones:** Función para "Reabrir Mesa" en caso de cobro accidental (anula la venta y devuelve los ítems a estado abierto).

### 1.2 Gestión de Producción y Recetas
- **Navegación por Páginas:** El detalle de recetas no usa diálogos; utiliza páginas completas accesibles vía URL (`?p_id=ID`), optimizando la experiencia en dispositivos móviles.
- **Recetas Anidables (Sub-recetas):**
    - Un Producto puede ser un ingrediente de otro Producto (ej: "Puré de Calabaza" dentro de "Galletita").
    - El costo se calcula recursivamente hacia arriba.
- **Rendimiento de Producción:**
    - Cada receta define cuánto rinde (ej: una tanda rinde 10 unidades o 500gr).
    - El costo unitario se calcula como `Costo Total Receta / Rendimiento`.
- **Precios Dinámicos:**
    - El precio de venta se calcula automáticamente en base a la fórmula de costos y extras.

### 1.3 Almacén de Ingredientes
- **Gestión Detallada:** Cada ingrediente tiene su propia página de detalle (`?i_id=ID`) donde se pueden editar costos, unidades y ubicación.
- **Propagación de Costos:** Al cambiar el costo de un ingrediente, todos los productos que lo utilicen actualizan su precio sugerido instantáneamente.
- **Protección de Integridad:** No se permite borrar ingredientes usados en recetas activas.

### 1.4 Configuración del Sistema
- Panel dedicado para gestionar parámetros globales.
- **Descuento por Efectivo:** Configuración del porcentaje (%) que se resta automáticamente en ventas de tipo "Efectivo".

### 1.5 Historial y Finanzas
- **Tabla de Ventas:** ID, fecha, productos, totales, ganancias y medio de pago.
- **Resumen de Caja:** 
    - Total General.
    - Total en Efectivo (con descuentos ya aplicados).
    - Total en Cuenta Bancaria (Tarjeta/QR/Transferencia).
- **Exportación:** Reporte completo en Excel.

---

## 2. Reglas de Negocio (Business Rules)

| Regla | Descripción |
| :--- | :--- |
| **Cálculo de Precio** | `Precio = (Costo MP * (1 + % Mano de Obra + % Merma)) * Multiplicador Ganancia`. |
| **Redondeo (MROUND)** | El precio final se redondea al múltiplo de **100** más cercano (Ej: 149 -> 100, 150 -> 200). |
| **Extras de Producción** | Se incluyen dos factores de recargo al costo de materia prima (MP): Mano de Obra (M.O) y Merma. |
| **Multiplicador** | El margen de ganancia es un multiplicador directo (Ej: 3.45) sobre el costo con extras. |
| **Prioridad de Pago** | El descuento por efectivo se aplica sobre el precio redondeado antes de finalizar la venta. |
| **Anidación** | Un producto 'A' puede usar al producto 'B' como ingrediente. El costo de 'B' se actualiza si cambian sus ingredientes base. |
| **Anulación** | Al reabrir una venta, se elimina el registro de `Sale` y los `Orders` asociados vuelven a `is_closed = 0`. |

---

## 3. Modelo de Datos

- **Ingredient:** Materia prima base con costo unitario.
- **Product:** Entidad híbrida que puede tener una receta O ser tratada como ingrediente si es una sub-receta.
- **Recipe:** Soporta referencias a `Ingredient` o `Product` (sub-receta).
- **Config:** Parámetros globales persistentes en base de datos.

---

## 4. Manejo de Casos Borde y Conflictos

### 4.1 Inmutabilidad Histórica (Snapshotting)
- Los valores de venta se "congelan" al cerrar la mesa para proteger reportes antiguos de cambios en la configuración actual.

### 4.2 Precedencia en Sub-Recetas (Hybrid Seeding)
- Si un ítem existe como Producto (con receta) y como Ingrediente (con costo fijo), el sistema **prioriza el costo de la receta**. Si la receta está vacía, cae al costo fijo del ingrediente.

### 4.3 Prevención de Ciclos
- Validación recursiva para evitar que una receta se contenga a sí misma.
