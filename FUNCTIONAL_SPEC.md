# Functional Specification - Bakery Sales Manager

This document is the **Single Source of Truth (SSoT)** for how the system works.

## 1. System Modules

### 1.1 Point of Sale (POS / Dashboard)
- **Order Management:**
    - Products are added per table (Table 0 = Counter).
    - **Editing:** items can be removed from an open tab before closing.
- **Sale Closing and Discounts:**
    - **Cash Discount:** a global discount (configurable in the settings panel) is applied automatically when paying with cash.
    - **POS Visibility:** the system shows the breakdown (Subtotal, Discount, Total) before confirming payment.
    - Payment methods: Cash, Card, Transfer, QR.
- **Corrections:** a "Reopen Table" function for accidental charges (voids the sale and returns its items to the open state).

### 1.2 Production & Recipe Management
- **Page-based Navigation:** recipe details don't use dialogs; they use full pages addressable via URL (`?p_id=ID`), optimizing the experience on mobile devices.
- **Nestable Recipes (Sub-recipes):**
    - A Product can be an ingredient of another Product (e.g. "Pumpkin puree" inside "Pumpkin cookies").
    - Cost is computed recursively upwards.
- **Production Yield:**
    - Each recipe defines how much it yields (e.g. one batch yields 10 units or 500gr).
    - Unit cost is computed as `Total Recipe Cost / Yield`.
- **Dynamic Prices:**
    - The sale price is computed automatically from the cost-plus-extras formula.

### 1.3 Ingredient Inventory
- **Detailed Management:** each ingredient has its own detail page (`?i_id=ID`) where cost, unit and location can be edited.
- **Cost Propagation:** when an ingredient's cost changes, every product that uses it updates its suggested price instantly.
- **Integrity Protection:** ingredients used in active recipes cannot be deleted.

### 1.4 System Settings
- Dedicated panel for global parameters.
- **Cash Discount:** configures the percentage (%) automatically subtracted from "Cash" sales.

### 1.5 History & Finance
- **Sales Table:** ID, date, products, totals, profit and payment method.
- **Register Summary:**
    - Grand total.
    - Cash total (with discounts already applied).
    - Bank account total (Card/QR/Transfer).
- **Export:** full report as Excel/CSV.

---

## 2. Business Rules

| Rule | Description |
| :--- | :--- |
| **Price Calculation** | `Price = (RawMaterialCost * (1 + Labor% + Waste%)) * ProfitMultiplier`. |
| **Rounding (MROUND)** | The final price is rounded to the nearest multiple of **100** (e.g. 149 -> 100, 150 -> 200). |
| **Production Extras** | Two surcharge factors are applied to the raw material (RM) cost: Labor and Waste. |
| **Multiplier** | The profit margin is a direct multiplier (e.g. 3.45) over the cost with extras. |
| **Payment Priority** | The cash discount is applied over the rounded price before finalizing the sale. |
| **Nesting** | Product 'A' can use product 'B' as an ingredient. The cost of 'B' updates when its base ingredients change. |
| **Voiding** | When reopening a sale, the `Sale` record is deleted and the associated `Orders` return to `is_closed = 0`. |

---

## 3. Data Model

- **Ingredient:** base raw material with a unit cost.
- **Product:** hybrid entity that can have a recipe OR be treated as an ingredient if it is a sub-recipe.
- **Recipe:** supports references to either `Ingredient` or `Product` (sub-recipe).
- **Config:** global parameters persisted in the database.

---

## 4. Edge Cases & Conflict Handling

### 4.1 Historical Immutability (Snapshotting)
- Sale values are "frozen" when the table is closed, protecting old reports from changes to the current configuration.

### 4.2 Sub-recipe Precedence (Hybrid Seeding)
- If an item exists both as a Product (with a recipe) and as an Ingredient (with a fixed cost), the system **prioritizes the recipe cost**. If the recipe is empty, it falls back to the ingredient's fixed cost.

### 4.3 Cycle Prevention
- Recursive validation prevents a recipe from containing itself.
