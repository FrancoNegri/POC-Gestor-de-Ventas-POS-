import pytest
from src.models import Ingredient, Product, Recipe
from src.services.catalog_service import CatalogService

def test_recipe_item_unit_association(db_session):
    """
    Verifies a recipe item keeps the relationship with the ingredient unit.
    """
    # 1. Create an ingredient with a specific unit
    flour = Ingredient(name="000 flour", unit="kg", cost=500.0)
    db_session.add(flour)
    db_session.commit()
    
    # 2. Create a product
    pan = Product(name="Pan Casero", yield_amount=1.0)
    db_session.add(pan)
    db_session.commit()
    
    # 3. Link in a recipe
    catalog_service = CatalogService(db_session)
    catalog_service.add_recipe_item(pan.id, quantity=0.5, ingredient_id=flour.id)
    
    # 4. Validate we can recover the unit from the recipe
    recipe_item = db_session.query(Recipe).filter_by(product_id=pan.id).first()
    assert recipe_item.ingredient.unit == "kg"
    assert recipe_item.quantity == 0.5
    # Logical representation: "0.5 kg of 000 flour"
