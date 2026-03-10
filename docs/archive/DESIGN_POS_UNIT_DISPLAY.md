# Technical Design Document: POS Product Unit Display

## Goal
Improve the user experience in the Point of Sale (POS) dashboard by explicitly showing the unit of measurement (e.g., grams, units) for the selected product. This helps avoid errors during order entry.

## Architectural Context
- **Layer:** UI (Presentation)
- **Files Affected:** `src/ui/dashboard.py`
- **Related Models:** `Product` (`yield_unit` field)

## Design Decisions
1. **Selection Mapping:** Instead of just having a mapping of `name: id`, the UI will fetch the `Product` objects or maintain a dictionary of `name: ProductObject`.
2. **Placement:** The unit will be displayed as a caption or helper text near the "Cantidad" input field.
3. **Tablet Optimization:** The text will be clear and legible. We will use `st.caption` for secondary information to keep the layout clean.

## Implementation Steps
1. Modify `render_dashboard_module` in `src/ui/dashboard.py`.
2. Fetch the list of active products as objects.
3. Create a dictionary mapping names to product objects.
4. After the `selectbox` for product selection, get the selected product object.
5. Display its `yield_unit` near the quantity input.

## Validation
- Manual verification in the UI.
- Ensure that for a product with `yield_unit="gr"`, it shows "Unidad: gr".
- Ensure that for a product with `yield_unit="unid."`, it shows "Unidad: unid.".
