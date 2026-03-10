import pytest
from src.services.sales_service import SalesService
from src.services.catalog_service import CatalogService
from src.models import Ingredient, Product, Recipe, Sale, Order

def test_prc_03_round_to_zero(db_session):
    """
    Scenario: Raw Price < $50.00. 
    MROUND(49, 100) should be 0.
    """
    catalog = CatalogService(db_session)
    # Cost 10, Margin 1.0 -> Price 10 -> Rounds to 0
    prod = Product(name="Tiny Item", profit_margin=1.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add(prod)
    db_session.commit()
    
    # We create a dummy ingredient to give it cost
    ing = Ingredient(name="Dust", unit="gr", cost=10.0)
    db_session.add(ing)
    db_session.commit()
    catalog.add_recipe_item(prod.id, ingredient_id=ing.id, quantity=1.0)
    
    assert catalog.get_suggested_price(prod.id) == 0.0

def test_hyb_02_recipe_precedence(db_session):
    """
    If a hybrid product has a recipe, it must ignore the fixed ingredient cost.
    """
    catalog = CatalogService(db_session)
    
    # 1. Fixed Ingredient Cost = 500
    ing_fixed = Ingredient(name="Hybrid", unit="kg", cost=500.0)
    # 2. Product with same name
    prod = Product(name="Hybrid", profit_margin=1.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add_all([ing_fixed, prod])
    db_session.commit()
    
    # 3. Add a recipe that costs 100
    ing_recipe = Ingredient(name="Cheap", unit="kg", cost=100.0)
    db_session.add(ing_recipe)
    db_session.commit()
    catalog.add_recipe_item(prod.id, ingredient_id=ing_recipe.id, quantity=1.0)
    
    # Cost should be 100 (from recipe), NOT 500 (from fixed ingredient)
    assert catalog.get_product_cost(prod.id) == 100.0

def test_his_01_negative_profit(db_session):
    """
    Ensures summary correctly calculates profit even if it's negative.
    """
    sales = SalesService(db_session)
    
    # Cost 100, Price 100 (Margin 1.0)
    prod = Product(name="Loss Leader", profit_margin=1.0, labor_cost=0.0, waste_rate=0.0)
    ing = Ingredient(name="Base", unit="u", cost=100.0)
    db_session.add_all([prod, ing])
    db_session.commit()
    # Add recipe
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1.0))
    db_session.commit()
    
    # Sale with 20% discount -> Price 80.
    # Profit = 80 - 100 = -20.
    from src.models import Config
    db_session.add(Config(key="cash_discount", value=0.2))
    db_session.commit()
    
    sales.add_to_order(1, prod.id, 1)
    sales.close_sale(1, "Efectivo")
    
    summary = sales.get_sales_summary()
    assert summary["total_profit"] == -20.0
