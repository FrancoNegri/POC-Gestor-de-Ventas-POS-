# Technical Design: Navigation and Module Separation

## 1. Goal
Improve navigation clarity by renaming existing menu items and separating "Productos" and "Recetas" into distinct modules.

## 2. Proposed Changes

### 2.1 Navigation Renaming
The sidebar navigation will be updated with the following labels:
- "Punto de Venta" -> "POS"
- "Productos y Recetas" -> "Productos" AND "Recetas" (split)
- "Inventario de Materia Prima" -> "Inventario"
- "Historial y Reportes" -> "Reportes"
- "Configuración" (remains the same)

### 2.2 Module Separation
The current `render_products_module` in `src/ui/products.py` handles both final products and intermediate recipes. It will be refactored to support filtering by `is_intermediate` status.

#### app.py
- Update `menu` and `menu_to_page` dictionaries.
- Update `current_page` logic to handle the new `recipes` page.
- Update the module rendering logic to call `render_products_module` with appropriate filters.

#### src/ui/products.py
- Modify `render_products_module` to accept a parameter `show_only` which can be `"products"`, `"recipes"`, or `"all"`.
- Adjust the UI headers and filters based on this parameter.

## 3. Implementation Plan

1.  **Phase 1: Research & Strategy** (Completed)
2.  **Phase 2: Execution**
    - Modify `src/ui/products.py` to support filtering.
    - Modify `app.py` to update navigation and integrate the split modules.
3.  **Phase 3: Validation**
    - Verify that "Productos" only shows final products.
    - Verify that "Recetas" only shows intermediate sub-recipes.
    - Verify that all other menu items are renamed correctly.
    - Run `pipeline.sh` to ensure no regressions.

## 4. Rationalization
Separating "Productos" and "Recetas" reduces conceptual overload and aligns better with a production pipeline model where final goods for sale are distinct from the intermediate preparations (recipes) used to make them. Renaming labels to shorter versions (POS, Inventario, Reportes) improves readability on tablet-oriented UIs.
