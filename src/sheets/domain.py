"""
Plain Python domain objects that mirror the SQLAlchemy models.
Used by SheetsStore/SheetsSession instead of ORM-mapped classes.
"""


class ShIngredient:
    __tablename__ = "ingredients"

    def __init__(self, **kw):
        self.id = kw.get("id")
        self.name = kw.get("name", "")
        self.unit = kw.get("unit", "")
        self.cost = kw.get("cost", 0.0)
        self.category = kw.get("category")
        self.location = kw.get("location")
        self.is_active = kw.get("is_active", True)

    def __repr__(self):
        return f"<ShIngredient(name='{self.name}', cost={self.cost})>"


class ShProduct:
    __tablename__ = "products"

    def __init__(self, **kw):
        self.id = kw.get("id")
        self.name = kw.get("name", "")
        self.yield_amount = kw.get("yield_amount", 1.0)
        self.yield_unit = kw.get("yield_unit", "unid.")
        self.profit_margin = kw.get("profit_margin", 1.0)
        self.labor_cost = kw.get("labor_cost", 0.0)
        self.waste_rate = kw.get("waste_rate", 0.0)
        self.is_active = kw.get("is_active", True)
        self.is_intermediate = kw.get("is_intermediate", False)
        self.display_order = kw.get("display_order", 9999)
        self.recipe_items = kw.get("recipe_items", [])

    def __repr__(self):
        return f"<ShProduct(name='{self.name}')>"


class ShRecipe:
    __tablename__ = "recipes"

    def __init__(self, **kw):
        self.id = kw.get("id")
        self.product_id = kw.get("product_id")
        self.ingredient_id = kw.get("ingredient_id")
        self.sub_product_id = kw.get("sub_product_id")
        self.quantity = kw.get("quantity", 0.0)
        # Populated at load / add time
        self.ingredient = kw.get("ingredient")
        self.sub_product = kw.get("sub_product")
        self.product = kw.get("product")

    def __repr__(self):
        return f"<ShRecipe(product_id={self.product_id}, qty={self.quantity})>"


class ShOrder:
    __tablename__ = "orders"

    def __init__(self, **kw):
        self.id = kw.get("id")
        self.table_number = kw.get("table_number", 0)
        self.product_id = kw.get("product_id")
        self.quantity = kw.get("quantity", 1)
        self.is_closed = kw.get("is_closed", 0)
        self.sale_id = kw.get("sale_id")
        self.created_at = kw.get("created_at")
        self.snapshot_product_name = kw.get("snapshot_product_name")
        self.snapshot_unit_price = kw.get("snapshot_unit_price")
        self.snapshot_unit_cost = kw.get("snapshot_unit_cost")
        self.product = kw.get("product")

    def __repr__(self):
        return f"<ShOrder(table={self.table_number}, closed={self.is_closed})>"


class ShSale:
    __tablename__ = "sales"

    def __init__(self, **kw):
        self.id = kw.get("id")
        self.total_amount = kw.get("total_amount", 0.0)
        self.payment_method = kw.get("payment_method", "Efectivo")
        self.extra_discount = kw.get("extra_discount", 0)
        self.sale_date = kw.get("sale_date")
        self.items = kw.get("items", [])

    def __repr__(self):
        return f"<ShSale(id={self.id}, total={self.total_amount})>"


class ShConfig:
    __tablename__ = "config"

    def __init__(self, **kw):
        self.id = kw.get("id")
        self.key = kw.get("key", "")
        self.value = kw.get("value", 0.0)

    def __repr__(self):
        return f"<ShConfig(key='{self.key}', value={self.value})>"


# All Sh* classes, used for isinstance checks
ALL_SH_CLASSES = (ShIngredient, ShProduct, ShRecipe, ShOrder, ShSale, ShConfig)

# Mapping from tablename → Sh* class
SH_CLASS_MAP = {cls.__tablename__: cls for cls in ALL_SH_CLASSES}

# Column headers per table (must match model fields exactly)
HEADERS = {
    "ingredients": ["id", "name", "unit", "cost", "category", "location", "is_active"],
    "products": [
        "id", "name", "yield_amount", "yield_unit", "profit_margin",
        "labor_cost", "waste_rate", "is_active", "is_intermediate", "display_order",
    ],
    "recipes": ["id", "product_id", "ingredient_id", "sub_product_id", "quantity"],
    "orders": [
        "id", "table_number", "product_id", "quantity", "is_closed", "sale_id",
        "created_at", "snapshot_product_name", "snapshot_unit_price", "snapshot_unit_cost",
    ],
    "sales": ["id", "total_amount", "payment_method", "extra_discount", "sale_date"],
    "config": ["id", "key", "value"],
}

TABLE_NAMES = list(HEADERS.keys())

# Per-class defaults applied when converting from SQLAlchemy instances
SH_DEFAULTS = {
    "products": {
        "is_active": True, "is_intermediate": False, "display_order": 9999,
        "yield_amount": 1.0, "yield_unit": "unid.", "profit_margin": 1.0,
        "labor_cost": 0.0, "waste_rate": 0.0,
    },
    "ingredients": {"is_active": True, "cost": 0.0},
    "orders": {"is_closed": 0, "quantity": 1},
    "sales": {"payment_method": "Efectivo", "extra_discount": 0, "total_amount": 0.0},
    "config": {"value": 0.0},
    "recipes": {"quantity": 0.0},
}
