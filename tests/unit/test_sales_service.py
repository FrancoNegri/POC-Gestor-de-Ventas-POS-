import pytest
from src.models import Ingredient, Product, Recipe, Order, Sale, Config
from src.services.sales_service import SalesService
from src.services.catalog_service import CatalogService

def test_close_sale_with_snapshots(db_session):
    """
    Verifies that closing a sale stores price and cost snapshots.
    """
    sales_service = SalesService(db_session)
    # Setup
    ing = Ingredient(name="Flour", unit="kg", cost=100)
    # Price = Cost * 2 = 200
    prod = Product(name="Bread", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0) 
    db_session.add_all([ing, prod])
    db_session.commit()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1))
    db_session.commit()
    
    sales_service.add_to_order(1, prod.id, 1)
    sale_id = sales_service.close_sale(1, "Card")
    
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    assert order.snapshot_product_name == "Bread"
    assert order.snapshot_unit_price == 200.0
    assert order.snapshot_unit_cost == 100.0

def test_add_and_remove_from_order(db_session):
    """
    Basic test for adding and removing items from a table.
    """
    sales_service = SalesService(db_session)
    prod = Product(name="Pastry", profit_margin=1.0, waste_rate=0.0)
    db_session.add(prod)
    db_session.commit()
    order_id = sales_service.add_to_order(1, prod.id, 1)
    
    order = db_session.get(Order, order_id)
    assert order is not None
    assert order.table_number == 1
    
    sales_service.remove_from_order(order_id)
    
    order = db_session.get(Order, order_id)
    assert order is None

def test_reopen_closed_sale(db_session):
    """
    Case: A sale is charged by mistake and the table must be reopened.
    """
    sales_service = SalesService(db_session)
    # Create a closed sale
    prod = Product(name="Test", profit_margin=1.0, waste_rate=0.0)
    db_session.add(prod)
    db_session.commit()
    sales_service.add_to_order(1, prod.id, 1)
    sale_id = sales_service.close_sale(1, "Card")
    
    # Reabrir
    sales_service.reopen_sale(sale_id)
    
    # The sale must no longer exist
    sale = db_session.get(Sale, sale_id)
    assert sale is None
    
    # The order must be open (is_closed=0)
    open_orders = sales_service.get_open_orders()
    assert len(open_orders) == 1
    assert open_orders[0].table_number == 1
    assert open_orders[0].sale_id is None

def test_dynamic_cash_discount(db_session):
    """
    Verifies the discount is taken from the configuration stored in the DB.
    """
    sales_service = SalesService(db_session)
    # Setup
    ing = Ingredient(name="Flour", unit="kg", cost=100)
    # Price base = 100 * 2.0 = 200
    prod = Product(name="Bread", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0) 
    db_session.add_all([ing, prod])
    db_session.commit()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1))
    
    # Configure a 20% discount (0.2)
    config = Config(key="cash_discount", value=0.2)
    db_session.add(config)
    db_session.commit()
    
    # Sale
    sales_service.add_to_order(1, prod.id, 1)
    sale_id = sales_service.close_sale(1, "Cash")
    
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    # 200 * (1 - 0.2) = 160
    assert order.snapshot_unit_price == 160.0

def test_extra_manual_discount(db_session):
    """
    Verifies the extra manual discount is added to the cash discount.
    """
    sales_service = SalesService(db_session)
    ing = Ingredient(name="Insumo", unit="u", cost=100)
    prod = Product(name="Prod", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0) # Price 200
    db_session.add_all([ing, prod])
    db_session.commit()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1))
    
    # 10% Cash + 5% Extra = 15% Total
    sales_service.add_to_order(1, prod.id, 1)
    # Default cash discount is 0.1 (10%)
    sale_id = sales_service.close_sale(1, "Cash", extra_discount_pct=5)
    
    sale = db_session.get(Sale, sale_id)
    assert sale.extra_discount == 5
    # 200 * (1 - 0.15) = 170
    assert sale.total_amount == 170.0
    
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    assert order.snapshot_unit_price == 170.0
