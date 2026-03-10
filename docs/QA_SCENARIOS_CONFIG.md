# QA Test Suite: Configuration & Historical Integrity

## 1. Objective
Validate that the global configuration system (specifically `cash_discount`) interacts correctly with the POS and maintains absolute data integrity in the "Historial" (History) module.

## 2. Functional Use Cases (Happy Path)

| ID | Case | Description | Expected Result |
| :--- | :--- | :--- | :--- |
| **UC-CFG-01** | Update Cash Discount | Change discount from 10% to 15% in the Config Panel. | The POS UI immediately reflects the new 15% calculation for "Efectivo". |
| **UC-CFG-02** | Cash Sale Workflow | Close a sale for $1000 with a 10% cash discount. | The Sale record shows $900. The "Historial" shows $900. |
| **UC-CFG-03** | Digital Sale Workflow | Close a sale for $1000 with "Tarjeta". | No discount applied. The Sale record shows $1000. |

## 3. Edge Cases & Failure Points

| ID | Case | Complexity | Failure Mode |
| :--- | :--- | :--- | :--- |
| **EC-CFG-01** | Zero/Extreme Discount | What if the user sets 0% or 100%? | 0% should work as no discount. 100% should result in a $0 sale. Logic must handle `0.0` without division errors. |
| **EC-CFG-02** | Mid-Order Config Change | Change the discount percentage while a table has an open order. | The final price must use the value active **at the moment of clicking 'Cobrar'**, not when the items were added. |
| **EC-CFG-03** | Retroactive Integrity | Change discount to 50%, then check a sale from yesterday (originally 10%). | **CRITICAL:** Yesterday's sale must still show the 10% price. Corrupting historical totals is a Level 1 Failure. |
| **EC-CFG-04** | Precision & Rounding | Product price is $333.33, discount is 10%. | Ensure the system doesn't lose cents in the snapshot (`333.33 * 0.9 = 299.997`). Should round to 2 decimal places in snapshots. |
| **EC-CFG-05** | Negative Margin Conflict | Discount is 20%, but the Product Margin is only 15%. | The sale will technically be at a loss. System should allow it but the "Historial" must correctly show a negative profit for that item. |

## 4. Interaction with "Historial" (Financial Logic)

1.  **Snapshot Verification:** Every `Order` linked to a `Sale` must have a `snapshot_unit_price`.
    *   *Formula:* `snapshot_unit_price = BaseSuggestedPrice * (1 - CurrentDiscount)`.
2.  **Profit Calculation:** 
    *   *Formula:* `Profit = snapshot_unit_price - snapshot_unit_cost`.
    *   **Risk:** If the discount is applied to the *Total* instead of the *Unit Price*, the per-item profit in the history might be wrong. Our current implementation applies it to the unit price snapshot, which is the correct approach for granular reporting.
3.  **Cierre de Caja (Cash Reconciliation):**
    *   "Efectivo" total in reports must equal the sum of `Sale.total_amount` where `payment_method == 'Efectivo'`.
