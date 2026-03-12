# Design Document: URL-Based Navigation (SPA Routing)

## 1. Objective
Ensure every main module and detail view has a unique, persistent URL. Fix the "back button" behavior where users were incorrectly redirected to the POS after closing a detail view.

## 2. Rationalization
The previous implementation used query parameters only for IDs (`p_id`, `i_id`), causing the system to lose context of the current module when those parameters were cleared. By introducing a `page` parameter, we can maintain the navigation state independently of the detail state.

## 3. Proposed Changes

### 3.1 App Orchestration (`app.py`)
- Map menu items to unique slugs:
  - "Punto de Venta" -> `pos`
  - "Productos y Recetas" -> `products`
  - "Inventario de Materia Prima" -> `inventory`
  - "Historial y Reportes" -> `history`
  - "Configuración" -> `settings`
- Use `st.query_params.get("page")` to set the initial state.
- Use `on_change` in the sidebar radio to update the URL immediately when a user clicks a menu item.

### 3.2 Detail Views (`src/ui/products.py` & `src/ui/inventory.py`)
- The "Volver" button will now clear ONLY the ID parameter (`p_id` or `i_id`), leaving the `page` parameter intact.
- This ensures the app reruns and stays in the correct parent module.

## 4. Implementation Plan
1. Update `app.py`:
   - Implement `page` param logic.
   - Add `on_change` callback for sidebar.
2. Update `src/ui/products.py`:
   - Modify "Volver" logic to `del st.query_params["p_id"]`.
3. Update `src/ui/inventory.py`:
   - Modify "Volver" logic to `del st.query_params["i_id"]`.
4. Verify navigation flow.
