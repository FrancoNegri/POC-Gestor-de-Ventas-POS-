# Technical Design: Hierarchical Inventory Organization

**Status:** Proposed  
**Author:** Gemini CLI  
**Date:** 2026-03-06

## 1. Objective
Improve the "Inventario" view by organizing ingredients into logical sections based on their Provider/Location and Category, making it easier to navigate large inventories on tablets.

## 2. Proposed Changes

### 2.1 Grouped Layout
**Problem:** A flat list of ingredients makes it hard to manage items coming from different providers or belonging to different categories.  
**Solution:** 
- **Main Sections:** Group by `Ingredient.location` (Provider).
- **Sub-Sections:** Within each location, group by `Ingredient.category`.
- **UI Element:** Use a combination of headers and containers to create a clear visual hierarchy.

### 2.2 Data Integrity
- Ensure items with `None` or empty strings for location/category are grouped under "General" or "Other" to prevent them from disappearing.

### 2.3 Tablet Optimization
- By removing redundant columns (Location/Category) from the rows, we increase the readability of the Name, Cost, and Unit columns.
- Larger spacing between sections reduces tap errors.

## 3. Implementation Plan

1.  **UI (`src/ui/inventory.py`):** 
    - Modify the rendering loop to perform grouping.
    - Render a header for each Location.
    - Render a sub-header/expander for each Category.
    - Render the ingredient grid inside the final category group.
2.  **Smoke Tests:** Update `tests/unit/test_ui_smoke.py` to ensure the grouping logic handles multiple items across different sections correctly.

## 4. Architectural Consistency
This remains a "Thin UI" change, processing the model instances returned by the `InventoryService`.
