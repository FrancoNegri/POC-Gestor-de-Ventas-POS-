"""
SheetsStore: loads all Google Sheets data into memory and handles writes.
Shared across reruns via st.cache_resource.
"""
import streamlit as st
from datetime import datetime

from .client import get_gspread_client
from .domain import (
    ShIngredient, ShProduct, ShRecipe, ShOrder, ShSale, ShConfig,
    ALL_SH_CLASSES, SH_CLASS_MAP, HEADERS, TABLE_NAMES, SH_DEFAULTS,
)


# ─── Helpers ──────────────────────────────────────────────────────────────────

def _coerce(val, type_fn, default):
    try:
        return type_fn(val) if val not in ("", None) else default
    except (ValueError, TypeError):
        return default


def _to_bool(val):
    return str(val) not in ("0", "False", "false", "")


def _val_to_str(val) -> str:
    if val is None:
        return ""
    if isinstance(val, bool):
        return "1" if val else "0"
    if isinstance(val, datetime):
        return val.isoformat()
    return str(val)


def _parse_row(tablename: str, row: dict):
    """Parse a get_all_records() dict into a Sh* domain object."""
    g = row.get
    if tablename == "ingredients":
        return ShIngredient(
            id=_coerce(g("id"), int, None),
            name=str(g("name") or ""),
            unit=str(g("unit") or ""),
            cost=_coerce(g("cost"), float, 0.0),
            category=str(g("category") or "") or None,
            location=str(g("location") or "") or None,
            is_active=_to_bool(g("is_active", "1")),
        )
    if tablename == "products":
        return ShProduct(
            id=_coerce(g("id"), int, None),
            name=str(g("name") or ""),
            yield_amount=_coerce(g("yield_amount"), float, 1.0),
            yield_unit=str(g("yield_unit") or "unid."),
            profit_margin=_coerce(g("profit_margin"), float, 1.0),
            labor_cost=_coerce(g("labor_cost"), float, 0.0),
            waste_rate=_coerce(g("waste_rate"), float, 0.0),
            is_active=_to_bool(g("is_active", "1")),
            is_intermediate=_to_bool(g("is_intermediate", "0")),
            display_order=_coerce(g("display_order"), int, 9999),
        )
    if tablename == "recipes":
        return ShRecipe(
            id=_coerce(g("id"), int, None),
            product_id=_coerce(g("product_id"), int, None),
            ingredient_id=_coerce(g("ingredient_id"), int, None),
            sub_product_id=_coerce(g("sub_product_id"), int, None),
            quantity=_coerce(g("quantity"), float, 0.0),
        )
    if tablename == "orders":
        return ShOrder(
            id=_coerce(g("id"), int, None),
            table_number=_coerce(g("table_number"), int, 0),
            product_id=_coerce(g("product_id"), int, None),
            quantity=_coerce(g("quantity"), int, 1),
            is_closed=_coerce(g("is_closed"), int, 0),
            sale_id=_coerce(g("sale_id"), int, None),
            created_at=str(g("created_at") or "") or None,
            snapshot_product_name=str(g("snapshot_product_name") or "") or None,
            snapshot_unit_price=_coerce(g("snapshot_unit_price"), float, None),
            snapshot_unit_cost=_coerce(g("snapshot_unit_cost"), float, None),
        )
    if tablename == "sales":
        return ShSale(
            id=_coerce(g("id"), int, None),
            total_amount=_coerce(g("total_amount"), float, 0.0),
            payment_method=str(g("payment_method") or "Efectivo"),
            extra_discount=_coerce(g("extra_discount"), int, 0),
            sale_date=str(g("sale_date") or "") or None,
        )
    if tablename == "config":
        return ShConfig(
            id=_coerce(g("id"), int, None),
            key=str(g("key") or ""),
            value=_coerce(g("value"), float, 0.0),
        )
    return None


def _to_sh_domain(obj, tablename: str):
    """Convert any object (SQLAlchemy or Sh*) to the canonical Sh* domain class."""
    if isinstance(obj, ALL_SH_CLASSES):
        return obj
    domain_cls = SH_CLASS_MAP.get(tablename)
    if domain_cls is None:
        return obj
    headers = HEADERS[tablename]
    defaults = SH_DEFAULTS.get(tablename, {})
    kwargs = {}
    for h in headers:
        val = getattr(obj, h, None)
        if val is None and h in defaults:
            val = defaults[h]
        kwargs[h] = val
    # Initialize relationship containers
    if tablename == "products":
        kwargs["recipe_items"] = []
    elif tablename == "sales":
        kwargs["items"] = []
    return domain_cls(**kwargs)


# ─── SheetsStore ──────────────────────────────────────────────────────────────

class SheetsStore:
    """
    Loads all Google Sheets data into memory at init time.
    Mutations go to in-memory state immediately; writes to Sheets on commit().
    """

    def __init__(self, spreadsheet_id: str):
        self.spreadsheet_id = spreadsheet_id
        self._collections: dict[str, dict[int, object]] = {}
        self._worksheets: dict[str, object] = {}
        self._max_ids: dict[str, int] = {}
        self._load_all()

    # ─── Setup ────────────────────────────────────────────────────────────────

    def _open_spreadsheet(self):
        return get_gspread_client().open_by_key(self.spreadsheet_id)

    def _ensure_worksheets(self, spreadsheet):
        existing = {ws.title for ws in spreadsheet.worksheets()}
        for name in TABLE_NAMES:
            if name not in existing:
                ws = spreadsheet.add_worksheet(
                    title=name, rows=1000, cols=len(HEADERS[name]) + 2
                )
                ws.append_row(HEADERS[name])
            self._worksheets[name] = spreadsheet.worksheet(name)

    def _load_all(self):
        sp = self._open_spreadsheet()
        self._ensure_worksheets(sp)

        raw = {name: self._worksheets[name].get_all_records() for name in TABLE_NAMES}

        for tablename, rows in raw.items():
            coll = {}
            for row in rows:
                obj = _parse_row(tablename, row)
                if obj and obj.id is not None:
                    coll[obj.id] = obj
            self._collections[tablename] = coll
            self._max_ids[tablename] = max(coll.keys(), default=0)

        self._resolve_relationships()

    def _resolve_relationships(self):
        products = self._collections["products"]
        ingredients = self._collections["ingredients"]
        recipes = self._collections["recipes"]
        orders = self._collections["orders"]
        sales = self._collections["sales"]

        for recipe in recipes.values():
            recipe.ingredient = ingredients.get(recipe.ingredient_id) if recipe.ingredient_id else None
            recipe.sub_product = products.get(recipe.sub_product_id) if recipe.sub_product_id else None
            recipe.product = products.get(recipe.product_id) if recipe.product_id else None

        for product in products.values():
            product.recipe_items = [r for r in recipes.values() if r.product_id == product.id]

        for order in orders.values():
            order.product = products.get(order.product_id) if order.product_id else None

        for sale in sales.values():
            sale.items = [o for o in orders.values() if o.sale_id == sale.id]

    # ─── In-memory CRUD ───────────────────────────────────────────────────────

    def next_id(self, tablename: str) -> int:
        self._max_ids[tablename] = self._max_ids.get(tablename, 0) + 1
        return self._max_ids[tablename]

    def get_all(self, tablename: str) -> list:
        return list(self._collections[tablename].values())

    def get_by_id(self, tablename: str, obj_id: int):
        return self._collections[tablename].get(obj_id)

    def register_add(self, obj):
        tablename = obj.__class__.__tablename__
        self._collections[tablename][obj.id] = obj

    def register_delete(self, obj):
        tablename = obj.__class__.__tablename__
        self._collections[tablename].pop(obj.id, None)

    # ─── Sheets write ─────────────────────────────────────────────────────────

    def rewrite_table(self, tablename: str):
        """Rewrite a full worksheet from current in-memory state."""
        ws = self._worksheets[tablename]
        headers = HEADERS[tablename]
        rows = [
            [_val_to_str(getattr(obj, h, None)) for h in headers]
            for obj in self._collections[tablename].values()
        ]
        ws.clear()
        ws.append_row(headers)
        if rows:
            ws.append_rows(rows, value_input_option="RAW")


# ─── Cached factory ───────────────────────────────────────────────────────────

@st.cache_resource
def get_sheets_store() -> SheetsStore:
    spreadsheet_id = st.secrets["spreadsheet_id"]
    return SheetsStore(spreadsheet_id)
