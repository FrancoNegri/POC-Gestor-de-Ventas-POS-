import pytest
from src.services.inventory_service import InventoryService
from src.models import Ingredient
from src.services.exceptions import ValidationError

def test_get_ingredient_by_id(db_session):
    service = InventoryService(db_session)
    ing = Ingredient(name="Test", unit="kg", cost=10.0)
    db_session.add(ing)
    db_session.commit()
    
    fetched = service.get_ingredient_by_id(ing.id)
    assert fetched.name == "Test"
    assert fetched.id == ing.id

def test_update_ingredient_basic(db_session):
    service = InventoryService(db_session)
    ing = Ingredient(name="Old Name", unit="kg", cost=10.0, category="Others")
    db_session.add(ing)
    db_session.commit()
    
    service.update_ingredient(ing.id, name="New Name", category="Flours", cost=15.0)
    
    db_session.refresh(ing)
    assert ing.name == "New Name"
    assert ing.category == "Flours"
    assert ing.cost == 15.0
    assert ing.unit == "kg" # Unchanged

def test_update_ingredient_not_found(db_session):
    service = InventoryService(db_session)
    with pytest.raises(ValidationError) as exc:
        service.update_ingredient(9999, name="Fail")
    assert "Ingredient not found" in str(exc.value)
