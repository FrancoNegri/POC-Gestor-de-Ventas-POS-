"""
SheetsSession: mimics the SQLAlchemy Session interface over a SheetsStore.
Drop-in replacement for `with Session() as session:` blocks.
"""
from .store import SheetsStore, _to_sh_domain
from .domain import ShRecipe, ShOrder, ShSale, ALL_SH_CLASSES


# ─── Query proxy ──────────────────────────────────────────────────────────────

def _sort_val(obj, attr):
    """Stable sort key that puts None last and handles int/str types."""
    v = getattr(obj, attr, None)
    if v is None:
        return (True, "", 0)
    if isinstance(v, (int, float)):
        return (False, "", v)
    return (False, str(v), 0)


def _parse_order_col(col):
    """Extract (attr_name, is_descending) from a SQLAlchemy column expression."""
    # UnaryExpression (.desc() / .asc())
    if hasattr(col, "element") and hasattr(col, "modifier"):
        key = getattr(col.element, "key", None)
        mod_name = getattr(col.modifier, "__name__", "") or ""
        return key, "desc" in mod_name.lower()
    # InstrumentedAttribute
    if hasattr(col, "key"):
        return col.key, False
    if isinstance(col, str):
        return col, False
    return None, False


class _Query:
    def __init__(self, items: list, store: SheetsStore):
        self._items = items
        self._store = store

    def filter_by(self, **kwargs):
        items = [
            o for o in self._items
            if all(getattr(o, k, None) == v for k, v in kwargs.items())
        ]
        return _Query(items, self._store)

    def filter(self, *exprs):
        # Only supports callable predicates; SQLAlchemy expressions are handled
        # by rewriting the call sites that used func.lower() / JOIN patterns.
        items = self._items
        for expr in exprs:
            if callable(expr):
                items = [o for o in items if expr(o)]
        return _Query(items, self._store)

    def order_by(self, *cols):
        items = list(self._items)
        for col in reversed(cols):
            attr, reverse = _parse_order_col(col)
            if attr:
                items.sort(key=lambda o, a=attr: _sort_val(o, a), reverse=reverse)
        return _Query(items, self._store)

    def join(self, *args, **kwargs):
        # JOIN queries in catalog_service are rewritten to not use .join();
        # this is a no-op fallback for safety.
        return self

    def all(self) -> list:
        return list(self._items)

    def first(self):
        return self._items[0] if self._items else None

    def count(self) -> int:
        return len(self._items)


# ─── Session ──────────────────────────────────────────────────────────────────

class SheetsSession:
    """
    Wraps a SheetsStore and provides a SQLAlchemy-like session interface.

    Writes are staged in _pending_adds / _pending_deletes / _dirty_objects
    and flushed to Google Sheets on commit() by rewriting affected tables.
    """

    def __init__(self, store: SheetsStore):
        self._store = store
        self._pending_adds: list = []
        self._pending_deletes: list = []
        self._dirty_objects: list = []

    # ─── Read ──────────────────────────────────────────────────────────────

    def get(self, model_class, obj_id):
        tablename = getattr(model_class, "__tablename__", None)
        if not tablename:
            return None
        return self._store.get_by_id(tablename, obj_id)

    def query(self, model_class):
        tablename = getattr(model_class, "__tablename__", None)
        items = self._store.get_all(tablename) if tablename else []
        return _Query(items, self._store)

    # ─── Write ─────────────────────────────────────────────────────────────

    def add(self, obj):
        """Stage a new object for insertion. Assigns ID immediately."""
        tablename = obj.__class__.__tablename__
        # Convert SQLAlchemy ORM instances to plain Sh* objects
        sh_obj = _to_sh_domain(obj, tablename)
        # Assign ID on BOTH the original and converted objects
        if sh_obj.id is None:
            new_id = self._store.next_id(tablename)
            sh_obj.id = new_id
            try:
                obj.id = new_id  # let caller use obj.id after flush()
            except Exception:
                pass
        self._store.register_add(sh_obj)
        self._pending_adds.append(sh_obj)

    def delete(self, obj):
        """Stage an object for deletion and update in-memory relationships."""
        # Resolve to the Sh* instance in the store (handles SQLAlchemy instances)
        tablename = obj.__class__.__tablename__
        sh_obj = self._store.get_by_id(tablename, obj.id) or obj
        self._store.register_delete(sh_obj)
        self._pending_deletes.append(sh_obj)
        self._remove_from_relationships(sh_obj)

    def flag_updated(self, obj):
        """Mark an existing object as modified so it is persisted on commit()."""
        # Resolve to Sh* instance in store if needed
        if not isinstance(obj, ALL_SH_CLASSES):
            tablename = obj.__class__.__tablename__
            sh_obj = self._store.get_by_id(tablename, obj.id)
            if sh_obj and sh_obj not in self._dirty_objects:
                self._dirty_objects.append(sh_obj)
        elif obj not in self._dirty_objects:
            self._dirty_objects.append(obj)

    # ─── Transaction ───────────────────────────────────────────────────────

    def flush(self):
        # IDs are assigned in add(); nothing more needed.
        pass

    def commit(self):
        # Resolve relationships for new objects before writing
        for sh_obj in self._pending_adds:
            self._resolve_for(sh_obj)

        # Collect which tables need rewriting
        dirty_tables: set = set()
        for obj in self._pending_adds + self._pending_deletes + self._dirty_objects:
            dirty_tables.add(obj.__class__.__tablename__)

        for tablename in dirty_tables:
            self._store.rewrite_table(tablename)

        self._pending_adds.clear()
        self._pending_deletes.clear()
        self._dirty_objects.clear()

    def rollback(self):
        self._pending_adds.clear()
        self._pending_deletes.clear()
        self._dirty_objects.clear()

    # ─── Relationship helpers ──────────────────────────────────────────────

    def _resolve_for(self, obj):
        """Populate relationship attrs on a freshly added Sh* object."""
        if isinstance(obj, ShRecipe):
            products = {p.id: p for p in self._store.get_all("products")}
            ingredients = {i.id: i for i in self._store.get_all("ingredients")}
            obj.ingredient = ingredients.get(obj.ingredient_id)
            obj.sub_product = products.get(obj.sub_product_id)
            obj.product = products.get(obj.product_id)
            if obj.product_id and obj.product and hasattr(obj.product, "recipe_items"):
                obj.product.recipe_items.append(obj)
        elif isinstance(obj, ShOrder):
            products = {p.id: p for p in self._store.get_all("products")}
            obj.product = products.get(obj.product_id)
        elif isinstance(obj, ShSale):
            obj.items = []  # orders link to sale via their sale_id

    def _remove_from_relationships(self, obj):
        """Keep in-memory relationship lists consistent after a delete."""
        if isinstance(obj, ShRecipe):
            product = self._store.get_by_id("products", obj.product_id)
            if product and hasattr(product, "recipe_items"):
                product.recipe_items = [r for r in product.recipe_items if r.id != obj.id]
        elif isinstance(obj, ShOrder) and obj.sale_id:
            sale = self._store.get_by_id("sales", obj.sale_id)
            if sale and hasattr(sale, "items"):
                sale.items = [o for o in sale.items if o.id != obj.id]

    # ─── Context manager ───────────────────────────────────────────────────

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if exc_type:
            self.rollback()
        return False
