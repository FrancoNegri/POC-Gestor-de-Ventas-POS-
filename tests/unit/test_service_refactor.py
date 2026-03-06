import pytest
from src.models import Product, Ingredient, Order, Sale
from src.services.catalog_service import CatalogService
from src.services.inventory_service import InventoryService
from src.services.sales_service import SalesService

def test_catalog_get_active_salable_products(db_session):
    """Test retrieving products that are active and not intermediate."""
    service = CatalogService(db_session)
    p1 = Product(name="Salable", is_active=True, is_intermediate=False)
    p2 = Product(name="Intermediate", is_active=True, is_intermediate=True)
    p3 = Product(name="Inactive", is_active=False, is_intermediate=False)
    db_session.add_all([p1, p2, p3])
    db_session.commit()
    
    products = service.get_active_salable_products()
    assert len(products) == 1
    assert products[0].name == "Salable"

def test_inventory_get_all_active_ingredients(db_session):
    """Test retrieving all active ingredients."""
    service = InventoryService(db_session)
    i1 = Ingredient(name="Active", unit="kg", cost=10, is_active=True)
    i2 = Ingredient(name="Inactive", unit="kg", cost=10, is_active=False)
    db_session.add_all([i1, i2])
    db_session.commit()
    
    ingredients = service.get_all_active_ingredients()
    assert len(ingredients) == 1
    assert ingredients[0].name == "Active"

def test_sales_get_open_orders(db_session):
    """Test retrieving all open orders."""
    service = SalesService(db_session)
    p = Product(name="P")
    db_session.add(p)
    db_session.flush()
    o1 = Order(product_id=p.id, quantity=1, is_closed=0, table_number=1)
    o2 = Order(product_id=p.id, quantity=1, is_closed=1, table_number=1)
    db_session.add_all([o1, o2])
    db_session.commit()
    
    open_orders = service.get_open_orders()
    assert len(open_orders) == 1
    assert open_orders[0].is_closed == 0
