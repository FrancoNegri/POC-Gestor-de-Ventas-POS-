# Technical Design Document: Numeric Input Consistency

## Goal
Ensure all numerical input fields in the application trigger the numeric keypad on tablets and mobile devices by using `st.number_input`, providing a consistent and user-friendly experience as per the recent user directive.

## Architectural Context
- **Layer:** UI (Presentation)
- **Files Affected:** `src/ui/dashboard.py`, `src/ui/products.py`, `src/ui/inventory.py`, `TECH_DECISIONS.md`
- **Previous Decision:** Section 3.1 of `TECH_DECISIONS.md` originally mandated `st.text_input` due to concerns with `st.number_input`'s behavior (reset to 0 on losing focus). This decision is being overruled to prioritize the numeric keypad display.

## Design Decisions
1. **Tool Change:** Replace `st.text_input` with `st.number_input` for all quantity, cost, yield, and margin fields.
2. **Simplified Validation:** Remove manual string normalization (replacing `,` with `.`) as `st.number_input` handles numeric validation and float conversion natively.
3. **Step Configuration:** Use appropriate `step` values (e.g., `1.0` or `0.01`) to allow for fractional inputs where necessary.

## Implementation Steps
1. Modify `src/ui/dashboard.py`: Change "Cantidad" input.
2. Modify `src/ui/products.py`: Change "Cant.", "Rendimiento", and "Margen Ganancia" inputs.
3. Modify `src/ui/inventory.py`: Change "Precio Total" and "Cantidad" inputs.
4. Update `TECH_DECISIONS.md`: Revise section 3.1.

## Validation
- Verify that the application builds and runs via `pipeline.sh`.
- Ensure integration tests (especially those involving numeric conversion) still pass.
