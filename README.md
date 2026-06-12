# Bakery Sales Manager — Python & Streamlit POS

A point-of-sale and cost-management system for a real bakery, built entirely in Python. It replaces an Excel-based workflow with a touch-first web app: recipe costing, dynamic pricing, table management and sales reporting — no JavaScript required.

![App screenshot](docs/screenshot.png)

## Highlights

- **Point of Sale:** fast product entry per table (or counter), open-tab tracking, cash discounts and multiple payment methods (Cash, Card, QR, Transfer).
- **Recipes & Costing:** nested recipes (a product can be an ingredient of another product) with recursive cost calculation; changing one ingredient's cost propagates to every product that uses it.
- **Dynamic Pricing:** `Price = (RawMaterialCost * (1 + Labor% + Waste%)) * ProfitMultiplier`, rounded to the nearest 100 — replicating (and validated against) the bakery's original Excel sheets.
- **Historical Immutability:** sale prices and costs are snapshotted at checkout, so old reports survive future price changes.
- **Real Seed Data:** the database is seeded from the bakery's actual cost/recipe spreadsheets (~200 products, ~170 ingredients), with validation scripts asserting that computed prices match the original Excel.
- **Layered Architecture:** SQLAlchemy models → service layer (business rules, custom exceptions) → Streamlit UI, with 69 unit/integration tests.

## Tech Stack

Python 3.12 · Streamlit · SQLAlchemy · SQLite · pandas · pytest · Docker

## Run Locally

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

The app seeds itself on first run if the database is empty. To force a fresh re-seed:

```bash
python seed_all.py
```

## Run with Docker

```bash
docker-compose up -d --build
```

The application will be available at `http://localhost:8084`. The full build-seed-validate-test pipeline can be run with `./pipeline.sh`.

## Project Structure

- `app.py` — Streamlit entry point: navigation, session injection, global styling.
- `src/models/` — SQLAlchemy models (`Ingredient`, `Product`, `Recipe`, `Order`, `Sale`, `Config`).
- `src/services/` — business logic: catalog/costing, sales, inventory, configuration, domain exceptions.
- `src/ui/` — Streamlit view modules (POS dashboard, products, inventory, reports, settings).
- `seeds/` + `seed_all.py` — real-world data exported from the bakery's Excel and its import pipeline.
- `scripts/` — post-seed validation (price and ordering consistency against the source spreadsheets).
- `tests/` — unit and integration suites (`pytest`).
- `FUNCTIONAL_SPEC.md` — functional single source of truth.
- `TECH_DECISIONS.md` — architecture and technology decisions.

## Business Rules (summary)

| Rule | Description |
| :--- | :--- |
| **Price formula** | `(RawMaterial * (1 + Labor + Waste)) * Multiplier`, then MROUND to 100. |
| **Nesting** | Product A can use product B as an ingredient; costs resolve recursively with cycle prevention. |
| **Cash discount** | A configurable global % applied automatically to cash sales. |
| **Voiding** | Reopening a sale deletes the `Sale` record and returns its orders to the open state. |
| **Integrity** | Ingredients used by active recipes cannot be deleted. |

See [FUNCTIONAL_SPEC.md](FUNCTIONAL_SPEC.md) for the full specification.
