# Technical Design: Product Sorting based on CSV

## Goal
Products in the product view should be sorted according to the order defined in `seeds/ganancia.csv`.

## Proposed Changes

### 1. Model Update
Add a `display_order` field to the `Product` model in `src/models/product.py`.
- `display_order = Column(Integer, default=9999)`

### 2. Seeding Logic Update
Update `seed_recipes.py` to populate `display_order` when reading `seeds/ganancia.csv`.
- Iterate through the lines of `ganancia.csv`.
- For each product name found, assign its line number (or a sequence) as `display_order`.

### 3. Service Layer Update
Modify `CatalogService` in `src/services/catalog_service.py` to include `order_by(Product.display_order, Product.name)` in its query methods:
- `get_active_salable_products`
- `get_all_active_products`

### 4. UI Layer
No changes needed in `src/ui/products.py` if the service layer handles the sorting.

## Testing Strategy

### Unit Tests
- Test that `CatalogService` methods return products in the correct order based on `display_order`.
- Test that `update_profit_margins` in `seed_recipes.py` correctly assigns `display_order`.

### Integration Tests
- Seed the database and verify the product list order matches the CSV sequence.

## Edge Cases
- Products not in `ganancia.csv`: Should have a default high `display_order` (e.g., 9999) to appear at the end, sorted alphabetically.
- Intermediate products: `ganancia.csv` mostly contains final products. Sub-recipes might not be there. They should also be handled gracefully.
- Blank lines in CSV: Should be ignored.
- Case sensitivity: Names in CSV should match names in DB (case-insensitive search recommended).
