# Technical Design: Architectural Improvements & Standardizations

**Status:** Proposed  
**Author:** Gemini CLI  
**Date:** 2026-03-06

## 1. Objective
Refine the existing Layered Architecture to improve maintainability, testability, and consistency, adhering to the mandates defined in `GEMINI.md`.

## 2. Proposed Changes

### 2.1 Domain-Specific Exceptions
**Problem:** The application uses generic `Exception` and `ValueError`, making it difficult for the UI to provide specific feedback and for tests to assert specific failure modes.  
**Solution:** Implement a dedicated exception module `src/services/exceptions.py`.
- `BusinessError(Exception)`: Base class for all domain errors.
- `EntityNotFoundError(BusinessError)`: When a product or ingredient is missing.
- `CircularDependencyError(BusinessError)`: For recursive recipe cycles.
- `InconsistentDataError(BusinessError)`: For invalid quantities or yields.

### 2.2 Strict UI-Service Separation
**Problem:** `src/ui/dashboard.py` and other UI modules perform direct SQLAlchemy queries.  
**Solution:**
- Move all queries from UI modules to their respective services.
- Example: `CatalogService.get_active_salable_products()` should replace direct queries in `dashboard.py`.
- UI should only interact with Services and Data Transfer Objects (or Model instances if acceptable by the project's current pattern).

### 2.3 Enhanced Product Modeling
**Problem:** `Product.yield_amount` lacks a unit of measure, leading to potential ambiguity in sub-recipe usage.  
**Solution:** 
- Add `yield_unit` (String, default="unid.") to the `Product` model.
- Update `CatalogService.create_product_with_recipe` to accept and persist `yield_unit`.
- **Validation:** While the cost calculation remains `total_cost / yield_amount`, the UI will display the unit to ensure the baker knows if the cost is per Kg, per Unit, or per Tray.
- **Edge Cases:** Handle null/empty units by defaulting to "unid." to maintain backward compatibility with existing seeds.

### 2.4 Optimized Cycle Detection
**Problem:** Cycle detection is currently a side effect of cost calculation, which is inefficient and harder to test in isolation.  
**Solution:** Implement an explicit `_is_reachable(current_id, target_id, visited)` method in `CatalogService` using a Depth-First Search (DFS) approach.
- **Pre-validation:** Before adding a sub-product `B` to product `A`, the service will check if `A` is reachable from `B`. If it is, adding the link `A -> B` would create a cycle.
- **Independence:** This logic will be independent of cost calculations, allowing for cleaner validation errors before any database transaction is finalized.
- **Edge Cases:** Handle deep nesting (e.g., A -> B -> C -> D -> A) and self-references (A -> A).

### 2.5 Centralized Configuration
**Problem:** Hardcoded SQLite paths in `src/models/base.py` and potentially other hardcoded business constants make the application fragile across different environments.  
**Solution:** Implement a `src/config.py` module using `pydantic-settings` or simple `os.getenv` with `dotenv`.
- **Environment Variables:** Load settings from a `.env` file.
- **Settings Class:** A centralized `Settings` object will provide:
    - `DATABASE_URL`: SQLite path.
    - `STREAMLIT_PORT`: For future-proofing deployment.
    - `DEFAULT_PROFIT_MARGIN`: Default for new products.
- **Decoupling:** Models and Services will consume these settings instead of hardcoding values.

## 3. Implementation Plan (TDD Approach)

1.  **Define Exceptions:** Create `src/services/exceptions.py`.
2.  **Refactor Services:** Update `CatalogService` and `SalesService` to throw new exceptions.
3.  **Update Tests:** Add unit tests for edge cases that specifically check for these exceptions.
4.  **Refactor UI:** Sequentially move queries from UI modules to Service methods.
5.  **Database Migration:** Add `yield_unit` to `Product` and update seed scripts.

## 4. Consistency Check
This design respects the **Layered Architecture** established in `REFACTOR_PLAN.md` and `TECH_DECISIONS.md`. It enhances the **Service Layer** to be the sole source of truth for business logic and data access, fulfilling the "Document First" and "OOP" mandates of `GEMINI.md`.
