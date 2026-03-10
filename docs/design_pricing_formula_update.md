# Design Document: Pricing Formula Update & Rounding

## 1. Objective
Update the product pricing formula to correctly include labor costs as a base extra and apply profit margins multiplicatively, followed by rounding up to the nearest 100 pesos.

## 2. Rationalization
The previous formula `Cost * (1 + Margin + Labor)` was additive and did not follow the business requirement of `(Cost + Extras) * Margin`. By treating labor as a base increase to the cost and then applying the profit margin, the system aligns with standard retail pricing practices. The rounding up to the nearest 100 pesos ensures consistent pricing for the bakery's customers.

## 3. Proposed Changes

### 3.1 Service Layer: `src/services/catalog_service.py`
Update `get_suggested_price(product_id)`:
- **New Formula:** `BaseCostWithExtras = Cost * (1 + labor_cost)`
- **Apply Margin:** `RawPrice = BaseCostWithExtras * (1 + profit_margin)`
- **Rounding:** `FinalPrice = math.ceil(RawPrice / 100) * 100`
- **Imports:** Add `import math`.

### 3.2 Unit Tests: `tests/unit/test_pricing_formula.py`
Update tests to reflect the new formula and rounding logic.
- Example: Cost $100, Labor 85% (0.85), Margin 100% (1.0).
  - `(100 * 1.85) * 2.0 = 370.0`
  - `ceil(370 / 100) * 100 = 400.0`

## 4. Architectural Consistency
- Follows **Layered Architecture**.
- **Minimalist Implementation**: Only modifies the core calculation logic.
- **TDD**: Updated tests will confirm the new logic.

## 5. Implementation Plan
1. Update `src/services/catalog_service.py`.
2. Update `tests/unit/test_pricing_formula.py`.
3. Verify all catalog and pricing tests.
