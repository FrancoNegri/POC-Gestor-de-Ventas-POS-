# QA Test Scenarios & User Edge Cases

This document outlines various ways a user might interact with the system, specifically focusing on potential mistakes, edge cases, and the expected system behavior to maintain logic and data integrity.

## 1. Point of Sale (POS) & Dashboard

| ID | User Story / Scenario | User Mistake / Action | Expected Outcome (System Guardrail) |
| :--- | :--- | :--- | :--- |
| **POS-01** | Adding items to a table | Enters a quantity of `0` or negative. | System shows an error message: "Mínimo 1 unidad". No order is created. |
| **POS-02** | Unit-based sales | Tries to enter `1.5` units for a product measured in "unid." | The UI uses an integer-only input; the user cannot physically enter decimals for these products. |
| **POS-03** | Gram-based sales (KG) | Enters `500` for a product measured in "kg". | System correctly interprets this as 500 grams (0.5 kg) and calculates price as `(Price per KG * 0.5)`. |
| **POS-04** | Accidental Double-Click | Clicks "AGREGAR PEDIDO" twice rapidly. | Two separate order entries are created. (Currently handled by Streamlit's state, but should be monitored for UI lag). |
| **POS-05** | Closing empty accounts | Clicks "COBRAR" on a table with no items. | The "COBRAR" button should not be visible or should show "No hay pedidos pendientes". |
| **POS-06** | Payment Method Selection | Forgets to change the payment method from the default. | Sale is processed with the default method. System applies the 10% cash discount *only* if "Efectivo" is explicitly selected. |

## 2. Catalog & Recipe Management

| ID | User Story / Scenario | User Mistake / Action | Expected Outcome (System Guardrail) |
| :--- | :--- | :--- | :--- |
| **CAT-01** | Nested Recipes | Product A uses Product B, which uses Product A. | System detects a **Circular Dependency** and rejects the addition with an error: "Cycle detected". |
| **CAT-02** | Deleting active resources | Tries to delete an Ingredient used in 3 active Recipes. | System blocks deletion and shows: "Ingredient is currently used in a recipe". |
| **CAT-03** | Deleting Intermediate Recipe | Tries to delete "Masa Madre" while used in "Pan Casero". | System blocks deletion and shows: "No se puede eliminar 'Masa Madre' porque se usa en: Pan Casero". |
| **CAT-04** | Yield Boundary | Sets "Rendimiento" to `0`. | System prevents saving or defaults to `1.0` to avoid division-by-zero errors in unit cost calculation. |
| **CAT-05** | Draft Abandonment | Starts creating a product, adds 5 ingredients, then navigates to another module. | The `st.session_state.draft_recipe` is maintained until the session ends or the product is saved. |
| **CAT-06** | Naming Collisions | Tries to create a new product with the same name as an existing one. | Database unique constraint triggers an error; system shows: "Product with this name already exists". |

## 3. Inventory (Almacén)

| ID | User Story / Scenario | User Mistake / Action | Expected Outcome (System Guardrail) |
| :--- | :--- | :--- | :--- |
| **INV-01** | Unit mismatch | Creates "Flour" in "gr" but uses it in "kg" in recipes. | The system currently treats units as literal. User must ensure unit consistency (Standardized to kg/gr/lt/ml/unid). |
| **INV-02** | Zero-cost items | Sets an ingredient cost to `$0`. | Allowed (e.g., for water or salt in small quantities), but unit cost calculation remains `$0`. |
| **INV-03** | Bulk update error | Uploads a CSV with missing "cost" column. | The seeder skips invalid rows and logs a warning. |

## 4. Sales History & Data Integrity

| ID | User Story / Scenario | User Mistake / Action | Expected Outcome (System Guardrail) |
| :--- | :--- | :--- | :--- |
| **HIS-01** | Post-Sale Inflation | Changes the price of "Bread" from $100 to $200 AFTER a sale. | The History module still shows the sale at $100. **Snapshots** protect historical accuracy. |
| **HIS-02** | Recipe Alteration | Deletes a sub-recipe used in a sale from last month. | The History module still shows the product name and cost at the time of sale. |
| **HIS-03** | Sale Reopening | Realizes a mistake in Table #5 AFTER closing the sale. | User clicks "ANULAR VENTA". Sale is deleted, and items return to the active POS for adjustment. |

## 5. Performance & UX (Tablet Focus)

| ID | User Story / Scenario | User Mistake / Action | Expected Outcome (System Guardrail) |
| :--- | :--- | :--- | :--- |
| **PER-01** | Rapid Navigation | Taps multiple recipe details in quick succession. | **Memoization** ensures the recursive cost calculation is instantaneous (<100ms), preventing UI hang. |
| **PER-02** | Large Data Load | Views the catalog with 500+ ingredients. | The UI uses a scrollable container (`st.container(height=...)`) to keep the "Add" forms always visible at the bottom. |
