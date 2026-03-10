# Design Document: Merma (Waste Rate) Field & Updated Pricing

## 1. Objective
Introduce a `% Merma` (Waste Rate) field to the product model and integrate it into the final pricing formula to more accurately reflect production costs.

## 2. Rationalization
Production often involves waste (e.g., evaporation, scraps). Including a configurable merma percentage ensures that the suggested price covers these hidden costs. The updated formula treats Labor and Merma as "Extras" added to the raw material cost before applying the profit margin.

## 3. Proposed Changes

### 3.1 Model Layer: `src/models/product.py`
- Add `waste_rate` column (Float, default 0.1).

### 3.2 Service Layer: `src/services/catalog_service.py`
Update `get_suggested_price(product_id)`:
- **New Formula:** 
  - `Extras = Cost * (labor_cost + waste_rate)`
  - `TotalCost = Cost + Extras`
  - `RawPrice = TotalCost * profit_margin`
  - `FinalPrice = MROUND(RawPrice, 100)` (Nearest 100, half away from zero)

### 3.3 Seeding Layer: `seed_recipes.py`
Update `update_profit_margins(session)`:
- Read `waste_rate` from `ganancia.csv`.
- Mapping:
  - Col 0: Name
  - Col 2: Labor Cost
  - Col 3: Waste Rate (New)
  - Col 5: Profit Margin

### 3.4 UI Layer: `src/ui/products.py`
- Update `show_recipe_dialog`:
  - Show "Merma" in the cost breakdown.
  - Add "Merma" input in the "Editar Parámetros" section.
- Update `render_products_module`:
  - Add "Merma" input in the "Crear Nuevo Producto" section.

## 4. Architectural Consistency
- Follows **Layered Architecture**.
- **Minimalist Implementation**: Surgical update to the existing pricing logic.
- **TDD**: Update `tests/unit/test_pricing_formula.py` to include merma.

## 5. Implementation Plan
1. Update `src/services/catalog_service.py` with the new formula.
2. Update `seed_recipes.py` to handle the new column in `ganancia.csv`.
3. Update `src/ui/products.py` for creation and editing.
4. Update `tests/unit/test_pricing_formula.py`.
5. Run full pipeline and verify seeding.
