# Technical Design Document: KG to GR Conversion in POS

## Goal
Ensure that products defined in kilograms (kg) in the catalog are interacted with in grams (gr) in the Point of Sale (POS) view for both display and quantity entry, while maintaining the base unit (kg) in the database for consistency with recipe costs.

## Architectural Context
- **Layer:** UI (Presentation) and Integration
- **Files Affected:** `src/ui/dashboard.py`, `tests/integration/test_pos_unit_conversion.py`
- **Related Models:** `Product` (`yield_unit`), `Order` (`quantity`)

## Design Decisions
1. **Entry Conversion:** If a product's `yield_unit` is "kg", the quantity input label will show "(gr)". The value entered by the user (e.g., 500) will be divided by 1000 before being stored in the `Order` table (e.g., 0.5).
2. **Display Conversion:** In the active orders list, if the product is in "kg", the quantity will be multiplied by 1000 and displayed with the "gr" suffix.
3. **Calculation Consistency:** Since `Order.quantity` will store the value in the base unit (kg) and `CatalogService.get_suggested_price` returns the price per base unit, the subtotal calculation `price * quantity` remains mathematically correct.

## Implementation Steps
1. Create integration tests to validate the 1000x conversion factor.
2. Modify `render_dashboard_module` in `src/ui/dashboard.py` to handle the input conversion.
3. Modify the "Cuentas Activas" display logic in `src/ui/dashboard.py` to show grams for kg-based products.

## Validation
- **Test Case:** Product "Masa Madre", Unit "kg", Price $100.
- **Input:** 500 (gr).
- **Stored:** 0.5 (kg).
- **Displayed in Orders:** "500.0x Masa Madre ($50.00)".
