# Extended QA Test Plan: Pricing, Seeding & UI Resilience

## 1. Pricing Logic & `MROUND` (Nearest 100)

| ID | Scenario | Input / Conditions | Expected Result |
| :--- | :--- | :--- | :--- |
| **PRC-01** | Round Down | Raw Price: $1249.99 | Final Price: $1200.00 |
| **PRC-02** | Round Half-Up | Raw Price: $1250.00 | Final Price: $1300.00 (Excel behavior) |
| **PRC-03** | Round to Zero | Raw Price: $49.99 | Final Price: $0.00. **Risk:** Salable product with no price. |
| **PRC-04** | Large Values | Raw Price: $1,500,051 | Final Price: $1,500,100 |

## 2. Merma (Waste Rate) & Extras

| ID | Scenario | Input / Conditions | Expected Result |
| :--- | :--- | :--- | :--- |
| **WST-01** | High Waste | Cost $100, Merma 1.0 (100%) | Extras = $100. Base for margin = $200. |
| **WST-02** | Zero Extras | Labor 0.0, Merma 0.0 | Price = Cost * Margin. |
| **WST-03** | Default Value | New product creation | Should default to 0.1 (10%) in UI, but 0.0 in Model for test safety. |

## 3. Hybrid Seeding (Masa Madre / Sub-recetas)

| ID | Scenario | Input / Conditions | Expected Result |
| :--- | :--- | :--- | :--- |
| **HYB-01** | Dual Identity | "Masa Madre" in `costos.csv` | Created as both Product and Ingredient. |
| **HYB-02** | Recipe Precedence | "Product X" has fixed cost AND recipe | `get_product_cost` should use recipe total. If recipe is empty, use fixed cost. |
| **HYB-03** | Case Sensitivity | "masa madre" vs "Masa Madre" | Lookups must be case-insensitive to avoid duplicates. |

## 4. UI & Theme Resilience

| ID | Scenario | Input / Conditions | Expected Result |
| :--- | :--- | :--- | :--- |
| **UI-01** | Dark Theme Readability | Detail Screen | No hardcoded white backgrounds. Text color adapts to theme. |
| **UI-02** | Touch Targets | Mobile/Tablet use | All buttons >44px height. Margin/Labor inputs easy to tap. |
| **UI-03** | Overflow | Very long product names | Layout does not break; names truncate or wrap gracefully. |

## 5. Financial History Protection

| ID | Scenario | Input / Conditions | Expected Result |
| :--- | :--- | :--- | :--- |
| **HIS-01** | Negative Profit | Discount > Margin | Sale allowed. Report shows negative profit accurately. |
| **HIS-02** | Formula Change | Today's formula is `(C+E)*M` | Sales from yesterday (old formula) must NOT recalculate. |
