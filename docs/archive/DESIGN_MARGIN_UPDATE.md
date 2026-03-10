# Technical Design Document: Profit Margin Update from CSV

## Goal
Automate the update of product profit margins based on the data provided in `seeds/ganancia.csv`. This ensures that suggested prices in the POS reflect the desired profitability for each recipe.

## Architectural Context
- **Layer:** Data Seeding / Maintenance
- **Files Affected:** `seed_recipes.py`, `seeds/ganancia.csv`, `tests/integration/test_margin_update.py`
- **Related Models:** `Product` (`profit_margin` field)

## Design Decisions
1. **Mapping Logic:** The script will match products by their exact `name` field in the database with the `receta` column in the CSV.
2. **Value Conversion:** The `% ganancia` column (e.g., `3,45`) will be converted to a decimal margin (e.g., `3.45`). Note: The CSV uses European-style decimal separators (`,`).
3. **Missing Data Handling:** 
   - If a product exists in the DB but not in the CSV, a warning will be printed to `stdout`.
   - Empty or invalid rows in the CSV will be skipped.
4. **Execution Flow:** The margin update will be integrated into the `seed_recipes.py` execution to ensure it runs as part of the standard deployment pipeline.

## Implementation Steps
1. Implement `update_profit_margins` in `seed_recipes.py`.
2. Add logic to handle the specific CSV structure (tab-separated or comma-separated depending on detection, though it looks like tab or semicolon based on the previous read). *Correction:* Looking at the `read_file` output, it appears to be tab-separated based on the spacing.
3. Integrate the call into `main`.

## Validation
- Run `pipeline.sh` and verify logs for "Margin updated for [product]" and warnings.
- New integration test case for margin application.
