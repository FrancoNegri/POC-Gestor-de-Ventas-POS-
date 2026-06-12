import pytest
from src.models import Ingredient, Product, Recipe
from src.services.inventory_service import InventoryService

def test_soft_delete_ingredient(db_session):
    """
    Case: Deleting an ingredient marks it inactive, it is not physically deleted.
    """
    service = InventoryService(db_session)
    ing = Ingredient(name="Levadura", unit="gr", cost=10)
    db_session.add(ing)
    db_session.commit()
    
    service.delete_ingredient(ing.id)
    
    # Recargar de BD
    db_session.expire_all()
    reloaded = db_session.get(Ingredient, ing.id)
    assert reloaded.is_active is False

from src.services.exceptions import EntityInUseError

def test_prevent_deletion_if_used_in_recipe(db_session):
    """
    Case: Deletion (even soft delete) is not allowed if used in a recipe.
    """
    service = InventoryService(db_session)
    ing = Ingredient(name="Sal", unit="gr", cost=1)
    prod = Product(name="Cookie")
    db_session.add_all([ing, prod])
    db_session.commit()
    
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=5))
    db_session.commit()
    
    with pytest.raises(EntityInUseError) as excinfo:
        service.delete_ingredient(ing.id)
    assert "used in a recipe" in str(excinfo.value).lower()
