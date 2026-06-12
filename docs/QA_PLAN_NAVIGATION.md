# QA Test Plan: URL Routing & Item Management

## 1. Objective
Validate that the migration to a page-based system (URL query parameters) is robust, handles invalid states gracefully, and maintains consistent database sessions across transitions.

## 2. Navigation & Routing Test Suite

| ID | Case | Input / Conditions | Expected Result |
| :--- | :--- | :--- | :--- |
| **NAV-01** | Deep Linking | Navigate directly to `?p_id=1` | Sidebar selects "Productos", UI renders Product 1 details immediately. |
| **NAV-02** | Invalid ID | Navigate to `?p_id=999999` | UI shows "Producto no encontrado" and a "Volver" button. No crash. |
| **NAV-03** | Context Switch | While in `?p_id=1`, click "POS" in sidebar | URL is cleared (`?`), POS module renders correctly. |
| **NAV-04** | Param Conflict | Manual URL manipulation: `?p_id=1&i_id=1` | App must prioritize based on `app.py` logic (currently `p_id` takes precedence) without crashing. |
| **NAV-05** | Browser Back | View Product -> Click Volver -> Click Browser Back | Browser history should ideally return to the detail view (depends on Streamlit state). |

## 3. Inventory Management (Edge Cases)

| ID | Case | Input / Conditions | Expected Result |
| :--- | :--- | :--- | :--- |
| **INV-01** | Impact Propagation | Change cost of "Harina" from 100 to 200 | All recipes using "Harina" must show updated suggested prices immediately. |
| **INV-02** | Delete in Use | Try to delete "Masa Madre" while used in "Pan" | Detail page shows `EntityInUseError` message. Item is NOT deleted. |
| **INV-03** | Unit Change | Change "kg" to "gr" without adjusting cost | Suggested prices of products using this will spike (Regression check: System works but math is user responsibility). |
| **INV-04** | Case Duplicate | Rename "harina" to "HARINA" | `update_ingredient` should check for unique name constraints if applicable. |

## 4. Mobile/Touch UX Verification

| ID | Case | Condition | Expected Result |
| :--- | :--- | :--- | :--- |
| **MOB-01** | Form Scrolling | Long recipe/ingredient form on mobile | Screen is scrollable; "Save" button is not hidden behind the keyboard. |
| **MOB-02** | Column Wrapping | 2-column layout on 360px width | Columns should wrap vertically or scale to maintain readability. |
| **MOB-03** | Sidebar Auto-close| Click menu item on mobile | Sidebar should ideally retract to show the content (Streamlit default behavior). |

## 5. Security & Session Integrity

| ID | Case | Condition | Expected Result |
| :--- | :--- | :--- | :--- |
| **SEC-01** | Session Leak | Rapidly click between Product and Inventory | Each module receives its own clean service instance; no cross-contamination of data. |
| **SEC-02** | XSS | Enter `<script>alert(1)</script>` in Name | Name is rendered as literal text; no script execution (Streamlit native protection). |
