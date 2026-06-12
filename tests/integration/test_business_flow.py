import pytest
from src.models import Ingredient, Product, Recipe, Order, Sale, Config
from src.services.catalog_service import CatalogService
from src.services.sales_service import SalesService
from src.services.inventory_service import InventoryService

def test_full_business_workflow(db_session):
    """
    Integration test: validates the complete business flow.
    1. Create ingredients.
    2. Create an intermediate product (sub-recipe).
    3. Create a final product that uses the intermediate.
    4. Make a cash sale (with discount).
    5. Validar que los snapshots protejan la historia ante cambios de precios.
    """
    catalog = CatalogService(db_session)
    sales = SalesService(db_session)
    inventory = InventoryService(db_session)
    
    # 1. Discount configuration
    db_session.add(Config(key="cash_discount", value=0.10)) # 10% descuento
    
    # 2. Inventario
    ing_flour = Ingredient(name="Flour", unit="kg", cost=100)
    ing_dulce = Ingredient(name="Dulce de Leche", unit="kg", cost=500)
    db_session.add_all([ing_flour, ing_dulce])
    db_session.commit()
    
    # 3. Intermediate product: Dough (yields 2 units, margin 1.0x, labor 0%, waste 0%)
    dough = Product(name="Base Dough", yield_amount=2, profit_margin=1.0, labor_cost=0.0, waste_rate=0.0, is_intermediate=True)
    db_session.add(dough)
    db_session.flush()
    catalog.add_recipe_item(dough.id, ingredient_id=ing_flour.id, quantity=1.0) # Total cost 100, unit 50

    # 4. Final product: Sandwich Cookie (yields 1, margin 2.0x, labor 0%, waste 0%)
    cookie = Product(name="Sandwich Cookie", yield_amount=1, profit_margin=2.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add(cookie)
    db_session.flush()
    catalog.add_recipe_item(cookie.id, sub_product_id=dough.id, quantity=1.0) # Cost 50
    catalog.add_recipe_item(cookie.id, ingredient_id=ing_dulce.id, quantity=0.1) # Cost 50 (500 * 0.1)
    # Sandwich Cookie total cost = 100. Suggested price = 200.
    
    db_session.commit()
    
    # Cost verification
    assert catalog.get_product_cost(cookie.id) == 100.0
    assert catalog.get_suggested_price(cookie.id) == 200.0
    
    # 5. Sale process (Table 1)
    sales.add_to_order(table_number=1, product_id=cookie.id, quantity=2)
    sale_id = sales.close_sale(table_number=1, payment_method="Cash")
    
    # 6. Sale validations
    sale = db_session.get(Sale, sale_id)
    # Price 200 * 2 units = 400. Minus 10% discount = 360.
    assert sale.total_amount == 360.0
    
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    assert order.snapshot_product_name == "Sandwich Cookie"
    assert order.snapshot_unit_price == 180.0 # 200 - 10%
    assert order.snapshot_unit_cost == 100.0
    
    # 7. Historical integrity: changing the flour cost must not affect the closed sale
    ing_flour.cost = 1000.0
    db_session.commit()
    
    db_session.refresh(order)
    assert order.snapshot_unit_cost == 100.0 # Snapshot is preserved
    assert catalog.get_product_cost(cookie.id) == 550.0 # The current cost does rise (500 + 50)
