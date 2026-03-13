# QA Plan: Product Sorting

## Objective
Verify that products in the UI are sorted according to the order in `seeds/ganancia.csv`.

## 1. Unit Testing Strategy

### 1.1 Model Update
- Verify `Product` has a `display_order` field.

### 1.2 Seeding Logic
- Mock `ganancia.csv` and verify that `update_profit_margins` assigns incremental `display_order` values to existing products.
- Verify that products not in the CSV get a default `display_order` (9999).

### 1.3 Service Layer
- Test `CatalogService.get_all_active_products` returns products sorted by `display_order`, then by name.
- Test `CatalogService.get_active_salable_products` returns products sorted by `display_order`, then by name.

## 2. Integration Testing Strategy
- Execute `seed_recipes.py`.
- Query the database to ensure `display_order` is populated correctly for a sample of products.
- Run a test that simulates fetching products and compares the order against the expected order from `ganancia.csv`.

## 3. Manual Verification
- Start the application.
- Navigate to "Catálogo de Productos".
- Compare the visual order with the rows in `seeds/ganancia.csv`.
- Search for a product and ensure search results still respect the sorting where possible (though filtered).

## 4. Regression Testing
- Ensure that creating a new product via UI still works.
- Ensure that new products appear at the end (default `display_order = 9999`).
