import pytest
from src.models import Product, Ingredient
from src.services.catalog_service import CatalogService

def test_create_product_with_yield_unit(db_session):
    """UC1: Create a product with a specific yield unit (e.g., 'kg')."""
    service = CatalogService(db_session)
    ing = Ingredient(name="Flour", unit="kg", cost=100)
    db_session.add(ing)
    db_session.commit()
    
    recipe = [{"type": "Ingrediente", "id": ing.id, "qty": 2.0}]
    # 2kg of flour @ 100/kg = 200 total cost. 
    # Yields 2kg. Unit cost = 100/kg.
    p = service.create_product_with_recipe(
        name="Bread Dough",
        yield_amount=2.0,
        yield_unit="kg",
        profit_margin=0.0,
        is_intermediate=True,
        recipe_items=recipe
    )
    
    assert p.yield_unit == "kg"
    assert service.get_product_cost(p.id) == 100.0

def test_nested_sub_recipe_with_kg_unit(db_session):
    """UC2: Using a sub-recipe with 'kg' as an ingredient in another recipe."""
    service = CatalogService(db_session)
    ing = Ingredient(name="Flour", unit="kg", cost=100)
    db_session.add(ing)
    db_session.commit()
    
    # Sub-recipe: Dough (yields 2kg)
    dough = service.create_product_with_recipe(
        name="Dough", yield_amount=2.0, yield_unit="kg", 
        profit_margin=0.0, is_intermediate=True, 
        recipe_items=[{"type": "Ingrediente", "id": ing.id, "qty": 2.0}]
    )
    
    # Final product: 1 loaf using 0.5kg of dough
    # Dough cost is 100/kg. 0.5kg cost = 50.
    loaf = service.create_product_with_recipe(
        name="Small Loaf", yield_amount=1.0, yield_unit="unid.",
        profit_margin=0.0, is_intermediate=False,
        recipe_items=[{"type": "Sub-Producto", "id": dough.id, "qty": 0.5}]
    )
    
    assert service.get_product_cost(loaf.id) == 50.0

def test_product_yield_unit_default(db_session):
    """Edge Case 1: Default yield unit should be 'unid.'."""
    # We test the model directly to see the default
    p = Product(name="No Unit Product", yield_amount=1.0)
    db_session.add(p)
    db_session.commit()
    assert p.yield_unit == "unid."

def test_massive_yield_amount_precision(db_session):
    """Edge Case 2: Massive yield amount with small unit (precision check)."""
    service = CatalogService(db_session)
    ing = Ingredient(name="Gold", unit="kg", cost=1000000)
    db_session.add(ing)
    db_session.commit()
    
    # Cost 1,000,000. Yield 10,000 units. Cost per unit = 100.
    p = service.create_product_with_recipe(
        name="Gold Dust", yield_amount=10000.0, yield_unit="gr",
        profit_margin=0.0, is_intermediate=True,
        recipe_items=[{"type": "Ingrediente", "id": ing.id, "qty": 1.0}]
    )
    assert service.get_product_cost(p.id) == 100.0
