import pytest
from src.services.inventory_service import InventoryService
from src.services.catalog_service import CatalogService
from src.models import Ingredient, Product, Recipe
from src.services.exceptions import EntityInUseError

def test_inv_01_cost_impact_propagation(db_session):
    """
    Verify that updating an ingredient cost updates downstream product prices.
    """
    inv_service = InventoryService(db_session)
    cat_service = CatalogService(db_session)
    
    # 1. Setup Ingredient ($100)
    ing = inv_service.create_ingredient("Flour", "kg", 100.0, 1.0)
    
    # 2. Setup Product (uses 1kg, Margin 2.0x -> Price 200)
    prod = cat_service.create_product_with_recipe(
        "Standard Bread", 1.0, "unid.", 2.0, False,
        [{"type": "Ingrediente", "id": ing.id, "qty": 1.0}],
        labor_cost=0.0, waste_rate=0.0
    )
    
    assert cat_service.get_suggested_price(prod.id) == 200.0
    
    # 3. Update Ingredient Cost to $200
    inv_service.update_ingredient(ing.id, cost=200.0)
    
    # 4. Verify Product Price is now $400
    assert cat_service.get_suggested_price(prod.id) == 400.0

def test_inv_02_delete_in_use_protection(db_session):
    """
    Verify that an ingredient used in a recipe cannot be deleted.
    """
    inv_service = InventoryService(db_session)
    cat_service = CatalogService(db_session)
    
    ing = inv_service.create_ingredient("Essential", "kg", 100.0, 1.0)
    prod = cat_service.create_product_with_recipe(
        "Dependent Prod", 1.0, "unid.", 1.0, False,
        [{"type": "Ingrediente", "id": ing.id, "qty": 1.0}]
    )
    
    # Attempt delete should fail
    with pytest.raises(EntityInUseError):
        inv_service.delete_ingredient(ing.id)
    
    # Ingredient should still be active
    db_session.refresh(ing)
    assert ing.is_active is True
