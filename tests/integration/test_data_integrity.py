import pytest
from src.models import Ingredient, Product, Recipe, Order
from src.services.catalog_service import CatalogService
from src.services.sales_service import SalesService

def test_full_product_creation_and_costing(db_session):
    """
    Simulates the UI flow: create ingredients -> create product with recipe -> validate cost.
    """
    catalog_service = CatalogService(db_session)
    
    # 1. Simular carga de ingredientes
    flour = Ingredient(name="Flour", unit="kg", cost=float("500.50"))
    egg = Ingredient(name="Huevo", unit="unidades", cost=float("120.00"))
    db_session.add_all([flour, egg])
    db_session.commit()
    
    # 2. Simulate creating a product with a recipe (Base Dough)
    # yield = 2.0, Margin = 1.5x (multiplier), labor = 0.0, waste = 0.0
    base_dough = Product(name="Base Dough", yield_amount=2.0, profit_margin=1.5, labor_cost=0.0, waste_rate=0.0, is_intermediate=True)
    db_session.add(base_dough)
    db_session.flush()
    
    catalog_service.add_recipe_item(base_dough.id, quantity=1.0, ingredient_id=flour.id)
    catalog_service.add_recipe_item(base_dough.id, quantity=6.0, ingredient_id=egg.id)
    db_session.commit()
    
    # 3. Validate calculations
    # Unit cost = 610.25
    expected_cost = 610.25
    actual_cost = catalog_service.get_product_cost(base_dough.id)
    assert actual_cost == expected_cost
    
    # Suggested price = 610.25 * 1.5 = 915.375 -> MROUND(915.375, 100) = 900.0
    expected_price = 900.0
    actual_price = catalog_service.get_suggested_price(base_dough.id)
    assert actual_price == expected_price

def test_sale_with_manual_quantity_input(db_session):
    """
    Simulates a sale where the quantity comes from a text input.
    """
    sales_service = SalesService(db_session)
    prod = Product(name="Bread", profit_margin=1.0, waste_rate=0.0) 
    db_session.add(prod)
    db_session.commit()
    
    # Simular entrada de texto "3"
    qty_input = "3"
    qty = int(qty_input)
    
    order_id = sales_service.add_to_order(table_number=1, product_id=prod.id, quantity=qty)
    
    order = db_session.get(Order, order_id)
    assert order.quantity == 3
