# Technical Design: Recipe Editing & Item Removal

**Status:** Proposed  
**Author:** Gemini CLI  
**Date:** 2026-03-06

## 1. Objective
Enable users to modify existing recipes by removing individual ingredients or sub-products and adding new ones without needing to recreate the entire product.

## 2. Proposed Changes

### 2.1 Service Layer (`CatalogService`)
- **`remove_recipe_item(recipe_id)`**: Delete a specific `Recipe` entry by its primary key.
- **`get_recipe_breakdown(product_id)` Update**: Include the `recipe_id` in the returned dictionary so the UI can reference it.
- **`add_recipe_item`**: Already exists but ensure it's exposed for use on existing products.

### 2.2 UI Layer (`src/ui/products.py`)

#### 2.2.1 Creation Phase (Drafts)
- Currently, users can only "Clear All".
- **Improvement:** Add a "Remove Last" button or, better, a way to remove specific entries from `st.session_state.draft_recipe`.

#### 2.2.2 Management Phase (Detail View)
- The detail view now shows a table.
- **Improvement:** Below the breakdown table, add an "Edit Components" expander.
- **Remove Action:** A selectbox containing current items and a "Remove Selected" button.
- **Add Action:** Re-use the selection logic (Ingredient/Sub-product + Qty) but applied directly to the `selected_p_id`.

## 3. Implementation Plan

1.  **Service (TDD):**
    - Update `get_recipe_breakdown` to include `id`.
    - Implement `remove_recipe_item(recipe_id)`.
2.  **Tests:** 
    - Add test case for removing an item and verifying cost recalculation.
3.  **UI Updates:**
    - Add "Remove Item" logic to the Draft section.
    - Add "Edit Recipe" section to the Detail view of existing products.
4.  **Validation:** `./pipeline.sh`.

## 4. Architectural Consistency
This follows the **Thin UI / Rich Service** pattern. All data manipulation happens via `CatalogService` methods, ensuring database integrity and cycle detection are always applied.
