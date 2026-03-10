# Technical Design Document: Sales History Summary Totals

## Goal
Implement a comprehensive sales summary in the "Historial" module that distinguishes between cash and bank/digital payments, providing clear visibility for cash reconciliation ("Cierre de Caja").

## Architectural Context
- **Layer:** Service (Logic) and UI (Presentation)
- **Files Affected:** `src/services/sales_service.py`, `src/ui/history.py`, `tests/unit/test_sales_service.py`
- **Related Models:** `Sale`, `Order` (for profit calculation via snapshots)

## Design Decisions
1. **Encapsulated Logic:** The calculation of totals and profits will be moved from the UI to a dedicated method in `SalesService`. This ensures consistency if we ever add an API or other interfaces.
2. **Profit Calculation:** Uses `snapshot_unit_price - snapshot_unit_cost` for each order item linked to a sale.
3. **Payment Grouping:**
   - **Cash:** `payment_method == "Efectivo"`
   - **Digital/Bank:** Everything else (Tarjeta, Transferencia, QR).
4. **UI Presentation:** Use `st.columns` to display four key metrics in a 2x2 grid for optimal tablet viewing.

## Implementation Steps
1. Add `get_sales_summary` to `SalesService`.
2. Add unit tests for the summary logic.
3. Refactor `src/ui/history.py` to use the new service method and display the additional metrics.

## Validation
- **Test Case:** 1 Cash Sale ($100), 1 Card Sale ($200).
- **Expected Summary:** Total $300, Cash $100, Digital $200.
