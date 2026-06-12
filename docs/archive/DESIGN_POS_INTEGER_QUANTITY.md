# Technical Design Document: POS Integer Quantity Enforcement

## Goal
Ensure that the Point of Sale (POS) dashboard only accepts integer quantities for products that are not measured in kilograms (e.g., units, trays, boxes). For kilogram-based products, the user enters grams, which can remain as floats to allow for precise weighing.

## Architectural Context
- **Layer:** UI (Presentation)
- **Files Affected:** `src/ui/dashboard.py`, `tests/integration/test_pos_unit_conversion.py`
- **Related Models:** `Product` (`yield_unit`)

## Design Decisions
1. **Conditional Input Type:**
   - **For `yield_unit == "kg"`:** Use `st.number_input` with `value=1.0` and `step=1.0` (Grams). This allows users to enter decimal grams if their scale is high-precision.
   - **For `yield_unit != "kg"`:** Use `st.number_input` with `value=1` and `step=1` (Integer). Streamlit forces integer-only interaction when the `value` and `step` are integers.
2. **Minimalist Implementation:** The logic will be handled directly in the UI layer before calling `sales_service.add_to_order`.

## Implementation Steps
1. Modify `src/ui/dashboard.py` to check the `yield_unit` before rendering the `number_input`.
2. Add a test case to verify that non-kg products result in integer quantities in the database.

## Validation
- **Test Case 1:** Select "Sandwich Cookie" (unid.). The input should only allow whole numbers (1, 2, 3...).
- **Test Case 2:** Select "Masa Madre" (kg). The input shows "(gr)" and allows entering 500 or 500.5.
