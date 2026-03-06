import pytest
from src.models import Ingredient, Product, Recipe
from src.services.inventory_service import InventoryService
from src.services.exceptions import ValidationError, EntityInUseError

def test_create_ingredient_zero_qty_raises_validation_error(db_session):
    """Test that creating an ingredient with zero quantity raises a ValidationError."""
    service = InventoryService(db_session)
    with pytest.raises(ValidationError) as excinfo:
        service.create_ingredient("Salt", "gr", 100, 0)
    assert "purchased quantity must be greater than 0" in str(excinfo.value).lower()

def test_delete_ingredient_in_use_raises_entity_in_use_error(db_session):
    """Test that deleting an ingredient used in a recipe raises an EntityInUseError."""
    service = InventoryService(db_session)
    ing = Ingredient(name="Sal", unit="gr", cost=1)
    prod = Product(name="Galleta")
    db_session.add_all([ing, prod])
    db_session.commit()
    
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=5))
    db_session.commit()
    
    with pytest.raises(EntityInUseError) as excinfo:
        service.delete_ingredient(ing.id)
    assert "used in a recipe" in str(excinfo.value).lower()
