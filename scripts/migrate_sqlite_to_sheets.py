"""
Migration script: reads all data from the local SQLite DB and writes it to Google Sheets.

Usage:
    PYTHONPATH=. python scripts/migrate_sqlite_to_sheets.py

Requires:
    - A populated sales_manager.db in the project root
    - .streamlit/secrets.toml with spreadsheet_id and gcp_service_account
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import streamlit as st
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from src.models import Ingredient, Product, Recipe, Order, Sale, Config
from src.sheets.store import SheetsStore, _val_to_str, HEADERS
from src.sheets.client import get_gspread_client


def _obj_to_row(obj, headers: list) -> list:
    return [_val_to_str(getattr(obj, h, None)) for h in headers]


def migrate():
    # ── Source: SQLite ─────────────────────────────────────────────────────
    db_path = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "sales_manager.db")
    if not os.path.exists(db_path):
        print(f"ERROR: {db_path} not found. Run seed_all.py first.")
        sys.exit(1)

    engine = create_engine(f"sqlite:///{db_path}", echo=False)
    Session = sessionmaker(bind=engine)

    with Session() as session:
        ingredients = session.query(Ingredient).all()
        products = session.query(Product).all()
        recipes = session.query(Recipe).all()
        orders = session.query(Order).all()
        sales = session.query(Sale).all()
        configs = session.query(Config).all()

    data = {
        "ingredients": ingredients,
        "products": products,
        "recipes": recipes,
        "orders": orders,
        "sales": sales,
        "config": configs,
    }

    counts = {k: len(v) for k, v in data.items()}
    print("Data to migrate:", counts)

    # ── Target: Google Sheets ──────────────────────────────────────────────
    spreadsheet_id = st.secrets["spreadsheet_id"]
    client = get_gspread_client()
    spreadsheet = client.open_by_key(spreadsheet_id)

    existing_sheets = {ws.title for ws in spreadsheet.worksheets()}

    for tablename, objects in data.items():
        headers = HEADERS[tablename]
        print(f"  Writing {tablename} ({len(objects)} rows)...")

        if tablename not in existing_sheets:
            ws = spreadsheet.add_worksheet(title=tablename, rows=max(len(objects) + 10, 100), cols=len(headers) + 2)
        else:
            ws = spreadsheet.worksheet(tablename)

        rows = [_obj_to_row(obj, headers) for obj in objects]
        ws.clear()
        ws.append_row(headers)
        if rows:
            ws.append_rows(rows, value_input_option="RAW")

    print("Migration complete.")
    print(f"Spreadsheet: https://docs.google.com/spreadsheets/d/{spreadsheet_id}/edit")


if __name__ == "__main__":
    migrate()
