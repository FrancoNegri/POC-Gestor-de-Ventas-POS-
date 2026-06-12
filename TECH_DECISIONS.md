# Technical Specifications - Sales Manager POC

This document details the technical decisions made for the development of the POC, including the migration to a more scalable, mobile-friendly architecture.

## 1. Tech Stack

| Component | Technology | Reason |
| :--- | :--- | :--- |
| **Language** | Python 3.12 | Simple syntax, high readability and a large library ecosystem. |
| **Web UI** | Streamlit | Enables functional, good-looking UIs using only Python. |
| **Database** | SQLite | Lightweight, serverless engine, ideal for persistent local storage. |
| **ORM** | SQLAlchemy 2.0 | Model management with modern typing and `session.get()` syntax. |
| **Containerization** | Docker | Eases deployment and guarantees environment consistency. |

## 2. Software Architecture (Layers)

1.  **Models (`src/models/`):** data schemas. The `Config` model was added for global parameter persistence.
2.  **Services (`src/services/`):**
    *   `CatalogService`: recursive cost calculations, cycle prevention and rounding logic.
    *   `ConfigService`: abstraction to read/write configuration in the DB with environment-variable fallbacks.
    *   `SalesService`: transaction management and snapshots.
3.  **UI (`src/ui/`):** decoupled modules that consume the services.

## 3. Technical Design Standards (UX/UI)

### 3.1 Page-based Navigation (Deep Linking)
- **Decision:** `st.dialog` modals for recipe and ingredient detail were removed, replaced by full-page views driven by `st.query_params` (`p_id`, `i_id`).
- **Reason:** drastically improves usability on phones, enables the browser "Back" button and avoids overflow issues in complex dialogs.

### 3.2 Rounding Strategy (MROUND)
- **Decision:** implemented as `math.floor(x/100 + 0.5) * 100`.
- **Reason:** matches Excel's `MROUND(x, 100)` behavior to stay consistent with the client's previous accounting processes.

### 3.3 Numeric Input Handling (Touch-First)
- **Standard:** `st.number_input` is used in all financial fields to trigger numeric keypads on tablets.

### 3.4 Global Extra Discount at the POS
- **Decision:** an extra percentage discount (integer value) can be applied when closing a sale.
- **Logic:** this discount is added to the cash discount (when applicable) before computing the final total and generating price snapshots.
- **Reason:** gives the operator flexibility for one-off promotions or courtesies without touching the base price catalog.

### 3.5 Table-free Responsive Design (Tablet/Mobile)
- **Decision:** table-like structures (headers and many columns) were replaced by simplified "List Item" / "Card" layouts.
- **Reason:** tables with more than 3 columns don't scale on small screens (they cram together or need horizontal scroll). The new design highlights the item name in bold and uses subtitles (`st.caption`) for metadata such as costs and units, with a single action button per row.
- **Benefit:** better readability, larger touch targets and visual consistency with the POS dashboard.

## 4. Costing & Seeding Logic

### 4.1 Hybrid Entity Model (Sub-recipes)
- **Decision:** certain products (e.g. Sourdough starter) are loaded simultaneously as a `Product` (with a recipe) and an `Ingredient` (with a fixed cost).
- **Precedence:** the catalog service prioritizes the dynamic recipe calculation. If the recipe has no items, it falls back to the ingredient's fixed cost. This allows flexibility during bulk data loading.

### 4.2 Final Price Formula
- **Formula:** `(RawMaterialCost * (1 + Labor + Waste)) * Margin`.
- **Decision:** labor and waste are treated as additional percentages over the raw material cost before applying the profit multiplier.

### 4.3 Yield Visibility and Editing
- **Decision:** the product/recipe detail view explicitly shows the Yield and the Total Recipe Cost, and allows editing the yield and its unit directly from the parameters panel.
- **Reason:** clarifies how ingredient costs translate into the product's unit cost, especially for batch preparations (e.g. a recipe that yields 50 croissants).

## 5. Integrity & Safety

- **Snapshots:** the `Order` table freezes `product_name`, `unit_price` and `unit_cost` when the sale closes, guaranteeing immutable historical reports.
- **UI: Bold Prices:** suggested sale prices are shown in bold (**$0.00**) for visibility in the catalog product list.
- **Cycle Validation:** DFS (Depth-First Search) over the catalog prevents a product from using itself as an ingredient.
- **Dynamic Configuration:** the cash discount is not hardcoded; it is read on every transaction, allowing policy changes without a service restart.
