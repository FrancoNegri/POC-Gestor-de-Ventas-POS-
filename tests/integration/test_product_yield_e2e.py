import pytest
from src.models import Ingredient, Product, Recipe
from src.services.catalog_service import CatalogService

def test_product_yield_and_costing_logic(db_session):
    """
    Verifies that yield correctly affects the unit cost
    and that the suggested price is based on that unit cost.
    """
    catalog = CatalogService(db_session)
    
    # 1. Ingrediente base
    flour = Ingredient(name="Flour", unit="kg", cost=100)
    db_session.add(flour)
    db_session.commit()
    
    # 2. Sub-recipe yielding 5kg
    # Total cost = 5kg flour = 500. 
    # Unit cost = 500 / 5 = 100.
    dough = Product(name="Base Dough", yield_amount=5.0, yield_unit="kg", labor_cost=0.0, waste_rate=0.0, profit_margin=1.0, is_intermediate=True)
    db_session.add(dough)
    db_session.flush()
    catalog.add_recipe_item(dough.id, ingredient_id=flour.id, quantity=5.0)
    
    # 3. Final product yielding 10 units, uses 1kg of dough
    # Total cost = 1kg dough = 100.
    # Unit cost = 100 / 10 = 10.
    # Margin = 2.0x -> price = 20. Rounds up to 100.
    pan = Product(name="Pan de Leche", yield_amount=10.0, yield_unit="pc.", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add(pan)
    db_session.flush()
    catalog.add_recipe_item(pan.id, sub_product_id=dough.id, quantity=1.0)
    db_session.commit()
    
    # Validaciones
    assert catalog.get_product_cost(dough.id) == 100.0
    assert catalog.get_product_cost(pan.id) == 10.0
    assert catalog.get_suggested_price(pan.id) == 0.0 # 10 * 2 = 20 -> MROUND(20, 100) = 0

def test_change_yield_updates_cost(db_session):
    """
    Verifies that changing a product's yield updates its unit cost.
    """
    catalog = CatalogService(db_session)
    ing = Ingredient(name="Insumo", unit="un", cost=100)
    db_session.add(ing)
    db_session.commit()
    
    # Yields 1 unit, cost 100
    prod = Product(name="Test Yield", yield_amount=1.0, profit_margin=1.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add(prod)
    db_session.flush()
    catalog.add_recipe_item(prod.id, ingredient_id=ing.id, quantity=1.0)
    db_session.commit()
    
    assert catalog.get_product_cost(prod.id) == 100.0
    
    # Change yield to 2 units -> unit cost must be 50
    prod.yield_amount = 2.0
    db_session.commit()
    assert catalog.get_product_cost(prod.id) == 50.0
