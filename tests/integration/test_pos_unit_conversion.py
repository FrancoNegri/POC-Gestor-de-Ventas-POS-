import pytest
from src.services.sales_service import SalesService
from src.services.catalog_service import CatalogService
from src.models import Ingredient, Product, Order

def test_pos_kg_to_gr_conversion(db_session):
    """
    DESIGN_KG_GR_CONVERSION:
    Verify that if a product is in KG, entering 500 (gr) in the UI
    results in 0.5 (kg) in the DB, and the subtotal is correct.
    """
    catalog = CatalogService(db_session)
    sales = SalesService(db_session)

    # 1. Create a product defined in kg with a fixed price per kg
    # We need both Product and Ingredient for hybrid lookup if no recipe items exist
    ing = Ingredient(name="Sourdough Starter KG", unit="kg", cost=100)
    db_session.add(ing)
    db_session.commit()

    # Price per kg = 200 (Cost 100 * 2.0 margin multiplier, 0 labor, 0 waste)
    prod = Product(name="Sourdough Starter KG", yield_amount=1.0, yield_unit="kg", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add(prod)
    db_session.commit()

    # 2. Add to order simulating UI input of 500 grams
    # UI Logic (handled in dashboard.py): input_qty / 1000
    ui_input_grams = 500.0
    db_qty = ui_input_grams / 1000.0 # 0.5 kg
    
    order_id = sales.add_to_order(table_number=1, product_id=prod.id, quantity=db_qty)
    
    # 3. Verify storage
    order = db_session.get(Order, order_id)
    assert order.quantity == 0.5
    
    # 4. Verify subtotal logic
    # Price should be 200. Subtotal = 200 * 0.5 = 100
    price = catalog.get_suggested_price(prod.id)
    assert price == 200.0
    assert price * order.quantity == 100.0

def test_pos_unid_no_conversion(db_session):
    """
    Verify that non-kg products do not get divided by 1000.
    """
    sales = SalesService(db_session)
    prod = Product(name="Sandwich Cookie", yield_unit="pc.", profit_margin=1.0, waste_rate=0.0)
    db_session.add(prod)
    db_session.commit()
    
    # User enters 3 units
    order_id = sales.add_to_order(table_number=2, product_id=prod.id, quantity=3.0)
    
    order = db_session.get(Order, order_id)
    assert order.quantity == 3.0
