# Refactoring Plan - Bakery Sales Manager

This document details the strategy used to migrate the original monolithic application (`app.py` + `database.py`) to a layered architecture, improving scalability, maintainability and testability. (Executed — kept for reference.)

## 1. Proposed Architecture

The code is split into three main layers:

1.  **Models (Data Layer):** database definitions (SQLAlchemy).
2.  **Services (Business Layer):** pure business logic (calculations, validations, transactions). **Must not depend on Streamlit.**
3.  **UI (Presentation Layer):** Streamlit user interface. Only calls the Services.

### Directory Structure

```
panaderia/
├── src/
│   ├── __init__.py
│   ├── models/          # DB entities (formerly database.py)
│   │   ├── __init__.py
│   │   ├── base.py      # SQLAlchemy configuration
│   │   ├── ingredient.py
│   │   ├── product.py
│   │   ├── order.py
│   │   └── sale.py
│   ├── services/        # Business logic
│   │   ├── __init__.py
│   │   ├── inventory_service.py  # Ingredient management
│   │   ├── catalog_service.py    # Products and recipes
│   │   └── sales_service.py      # Sales and orders
│   └── ui/              # Streamlit components
│       ├── __init__.py
│       ├── dashboard.py
│       ├── products.py
│       ├── inventory.py
│       └── history.py
├── tests/               # Pytest suites
│   ├── conftest.py
│   ├── unit/
│   └── integration/
├── app.py               # Entry point (orchestrator only)
└── database.py          # (To be removed/migrated)
```

## 2. Execution Steps

### Phase 1: Preparation and Testing
- [x] Install `pytest`.
- [x] Create basic smoke tests to ensure the current logic works before touching anything.

### Phase 2: Data Layer (Models)
- [x] Move the classes from `database.py` to `src/models/`.
- [x] Make sure the DB connection keeps working.

### Phase 3: Business Layer (Services)
- [x] Create `InventoryService`: move ingredient creation/editing logic.
- [x] Create `CatalogService`: move product, recipe and costing logic.
- [x] Create `SalesService`: move order logic, table grouping and sale closing.
- [x] **Test each service individually** with unit tests.

### Phase 4: Presentation Layer (UI)
- [x] Refactor `app.py` so it stops calling `session.query` directly.
- [x] Inject the services into the UI.
- [x] Split `app.py` into smaller modules under `src/ui/`.

## 3. Benefits
- **Testability:** profit calculations can be verified without opening a browser.
- **Safety:** the "don't delete if it has orders" logic lives in the Service, not in the UI button (preventing mistakes if the interface changes).
- **Scalability:** a REST API (FastAPI) can be added later reusing the same Services.
