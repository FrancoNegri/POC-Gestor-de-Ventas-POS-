# Design Document: Yield Visibility and Editability in Product Detail View

## 1. Problem Statement
The product and recipe detail views currently do not show the "Rendimiento" (yield) amount, making it difficult for users to understand how the unit cost is calculated from the total recipe cost. Additionally, there is no way to modify the yield or the yield unit from the detail view after the product is created.

## 2. Proposed Changes

### 2.1 UI Enhancements in `src/ui/products.py`
- **Cost Analysis Section:**
    - Add a display of "Rendimiento" (amount and unit).
    - Add a display of "Costo Total Receta" (calculated as `unit_cost * yield_amount`).
    - Only show these when `yield_amount != 1` to avoid clutter for simple products.
- **Edit Parameters Section:**
    - Add `Rendimiento` (numeric input).
    - Add `Unidad` (selectbox with standard units).
    - Update the save logic to persist these changes to the database.

### 2.2 Data Integrity
- Ensure `yield_amount` cannot be set to 0 to avoid division by zero errors in cost calculations. (Handled by `min_value=0.01` in the UI).

## 3. Rationale
Providing visibility into the yield amount clarifies the relationship between recipe composition and unit cost. Allowing edits directly in the detail view improves user experience by avoiding the need to recreate items if their production yield changes.

## 4. Verification Plan
- **Manual Verification:**
    - Open a product detail view.
    - Verify that Rendimiento and Costo Total Receta are displayed.
    - Change the Rendimiento value and save.
    - Verify that the unit cost updates correctly based on the new yield.
- **Automated Tests:**
    - Existing integration tests like `tests/integration/test_product_yield_e2e.py` already cover the logic of yield affecting cost. No new logic is added to the service layer, only UI visibility and update capability.
