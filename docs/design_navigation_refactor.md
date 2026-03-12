# Design Document: Navigation Refactor & Page-Based Details

## 1. Objective
Replace the current sidebar-based navigation and dialog-based details with a robust, URL-aware page system. This improves mobile usability and allows direct linking to specific products or modules.

## 2. Rationalization
Dialogs (modals) are notoriously difficult to use on small screens. Moving to a page-based system allows the browser's back button to work naturally and provides more real estate for complex recipe breakdowns. Using Streamlit's native `st.navigation` (or `st.query_params` fallback) enables URL routing.

## 3. Proposed Changes

### 3.1 App Orchestration (`app.py`)
- Transition from `st.sidebar.radio` to a dynamic routing system.
- Use `st.query_params` to detect if a specific product detail is requested (e.g., `?product_id=45`).
- Ensure the database session is handled consistently across page changes.

### 3.2 Product Module (`src/ui/products.py`)
- Refactor `render_products_module`:
  - If a `product_id` is present in `st.query_params`, render the **Full Page Detail** instead of the grid.
  - Remove `@st.dialog` wrapper.
  - Add a "Volver al Catálogo" button that clears query params.
- Support Slugs (Optional/Future): For now, we will use `product_id` for technical accuracy, but we can look up by name if a slug is provided.

### 3.3 Navigation Experience
- The sidebar will still show the main modules.
- Clicking "🔍" in the product grid will update `st.query_params` and trigger a rerun, showing the detail page.

## 4. Architectural Consistency
- **Minimalist**: We keep the logic in the UI layer but reorganize how functions are called.
- **Touch-First**: Page-based details provide larger touch targets than dialogs.

## 5. Implementation Plan
1.  Update `src/ui/products.py`:
    - Separate the "Grid View" from the "Detail View".
    - Modify the "🔍" button to set query params.
2.  Update `app.py`:
    - Logic to check `st.query_params` and override the main view if a detail is requested.
3.  Verify navigation flow on mobile-sized browser windows.
