# Technical Design: Enhanced Products & Recipes UI

**Status:** Proposed  
**Author:** Gemini CLI  
**Date:** 2026-03-06

## 1. Objective
Improve the "Productos Y Recetas" view to handle a large volume of data efficiently, provide clear cost breakdowns, and improve overall usability.

## 2. Proposed Changes

### 2.1 Master-Detail Pattern
**Problem:** `st.dataframe` row selection can be unintuitive or fail to trigger consistently in complex layouts.  
**Solution:** 
- Implement **Interactive Grid with Buttons**: Use a scrollable container with rows of `st.columns`.
- **Direct Action:** Each row contains a dedicated `st.button("🔍")`.
- **Reliability:** Buttons provide a clear, native Streamlit trigger for opening the `st.dialog`, ensuring 100% accessibility to recipe details.

### 2.2 Detailed Recipe Table
**Problem:** Bullet points are hard to read and lack specific cost data per item.  
**Solution:** Use a structured table for recipes.
- **Columns:**
    - `Type`: Ingredient or Sub-recipe.
    - `Item`: Name.
    - `Quantity`: Amount used.
    - `Unit`: Yield unit or Ingredient unit.
    - `Unit Cost`: Current cost of that item.
    - `Subtotal`: `Quantity * Unit Cost`.
- **Totals:** Show the sum of subtotals and the final unit cost (Subtotal Sum / Yield).

### 2.3 CatalogService: Recipe Breakdown
**Solution:** Add `get_recipe_breakdown(product_id)` to the service layer.
- This method will return a list of dictionaries, abstracting the cost calculation logic away from the UI.
- It will handle the recursion needed to get the latest costs of sub-products.

## 3. Implementation Plan

1.  **Service (TDD):** Add `get_recipe_breakdown` to `CatalogService`.
2.  **Tests:** Verify the breakdown returns correct subtotals for ingredients and nested sub-recipes.
3.  **UI:** Refactor `src/ui/products.py`.
    - Area 1: Global Search & Filters (by name, by type).
    - Area 2: Selection logic (which product are we inspecting?).
    - Area 3: Display of the selected product's details and the new recipe table.
    - Area 4: The "Create New Product" section remains but potentially moves to a separate tab or an expander to save space.

## 4. Architectural Consistency
This maintains the **Service Layer** as the source of business logic and the **UI Layer** as a thin presentation layer, adhering to `GEMINI.md`.
