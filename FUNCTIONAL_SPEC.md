# Especificación Funcional - Panadería Sales Manager

Este documento sirve como la **Única Fuente de Verdad (SSoT)** para el funcionamiento del sistema.

## 1. Módulos del Sistema

### 1.1 Punto de Venta (POS / Tablero de Control)
- **Gestión de Pedidos:** 
    - Carga de productos por mesa (Mesa 0 = Mostrador).
    - **Edición:** Posibilidad de eliminar ítems de una cuenta abierta antes del cierre.
- **Cierre de Venta y Descuentos:**
    - **Descuento por Efectivo:** Aplicación automática de un descuento global (configurable) si el pago es en efectivo.
    - Métodos de pago: Efectivo, Tarjeta, Transferencia, QR.
- **Correcciones:** Función para "Reabrir Mesa" en caso de cobro accidental (anula la venta y devuelve los ítems a estado abierto).

### 1.2 Gestión de Producción y Recetas (Módulo Avanzado)
- **Recetas Anidables (Sub-recetas):**
    - Un Producto puede ser un ingrediente de otro Producto (ej: "Puré de Calabaza" dentro de "Galletita").
    - El costo se calcula recursivamente hacia arriba.
- **Rendimiento de Producción:**
    - Cada receta define cuánto rinde (ej: una tanda rinde 10 unidades o 500gr).
    - El costo unitario se calcula como `Costo Total Receta / Rendimiento`.
- **Precios Dinámicos:**
    - El precio de venta no se escribe manualmente. Se calcula como: `Costo Unitario * (1 + % Margen de Ganancia)`.

### 1.3 Almacén de Ingredientes
- Registro de materia prima base con costos unitarios.
- No se permite borrar ingredientes usados en recetas o sub-recetas.

### 1.4 Historial y Finanzas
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
| **Cálculo de Precio** | `Precio = (Costo Materiales / Rendimiento) * (1 + % Margen)`. |
| **Prioridad de Pago** | El descuento por efectivo se aplica sobre el precio calculado antes de finalizar la venta. |
| **Anidación** | Un producto 'A' puede usar al producto 'B' como ingrediente. El costo de 'B' se actualiza si cambian sus ingredientes base. |
| **Anulación** | Al reabrir una venta, se elimina el registro de `Sale` y los `Orders` asociados vuelven a `is_closed = 0`. |

---

## 3. Modelo de Datos Proyectado (Próximos Cambios)

- **Ingredient:** Materia prima base.
- **Product:** Puede tener una receta de ingredientes base O de otros productos.
- **Recipe:** Ahora debe soportar `ingredient_id` OR `sub_product_id`.
- **Config:** Nueva tabla para parámetros globales (ej: `% Descuento Efectivo`).

---

## 4. Manejo de Casos Borde y Conflictos

### 4.1 Inmutabilidad Histórica (Snapshotting)
El sistema debe garantizar que los cambios futuros en recetas o costos no alteren los reportes del pasado.
- **Estrategia:** Al momento de confirmar una venta (`Sale`), los valores monetarios críticos se "congelan" en la tabla `Order`:
    - `snapshot_product_name`: Por si se renombra el producto.
    - `snapshot_unit_price`: Precio al que se vendió realmente.
    - `snapshot_unit_cost`: Costo de producción calculado en el momento exacto de la venta.
- **Reportes:** El historial de ventas SIEMPRE lee de estos campos `snapshot`, nunca recalcula desde las tablas `Recipe` o `Ingredient` actuales.

### 4.2 Integridad Referencial y Borrado Lógico
- **Borrado de Ingredientes:** No se permite borrar físicamente un ingrediente si está activo en alguna receta. Se implementará un **Soft Delete** (`is_active = False`) para archivarlo sin romper referencias históricas.
- **Borrado de Productos:** Si un producto tiene ventas históricas, no se elimina. Se marca como archivado para que no aparezca en el POS, pero se mantiene para reportes.

### 4.3 Prevención de Ciclos (Dependencias Circulares)
- Al crear recetas anidadas, el sistema validará que el Producto A no dependa de sí mismo, ni directa ni indirectamente (A -> B -> A). Si se detecta un ciclo, se rechaza la operación.
