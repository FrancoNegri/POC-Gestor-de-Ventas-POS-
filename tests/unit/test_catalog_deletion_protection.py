import pytest
from src.services.catalog_service import CatalogService
from src.services.inventory_service import InventoryService
from src.services.exceptions import EntityInUseError

def test_prevent_deletion_of_intermediate_recipe_in_use(db_session):
    """
    QA-CAT-DEL-01: Verify that a sub-recipe used in another recipe cannot be deleted.
    """
    cat_service = CatalogService(db_session)
    inv_service = InventoryService(db_session)
    
    # 1. Create base ingredient
    ing = inv_service.create_ingredient("Harina Special", "kg", 1000, 1.0)
    
    # 2. Create intermediate recipe (Product B)
    # Using 'is_intermediate=True'
    recipe_b = cat_service.create_product_with_recipe(
        name="Masa Base QA",
        yield_amount=1.0,
        yield_unit="kg",
        profit_margin=1.0,
        is_intermediate=True,
        recipe_items=[{"type": "Ingrediente", "id": ing.id, "qty": 1.0}]
    )
    
    # 3. Create final product (Product A) that uses B
    product_a = cat_service.create_product_with_recipe(
        name="Pan de Campo QA",
        yield_amount=1.0,
        yield_unit="unid.",
        profit_margin=3.0,
        is_intermediate=False,
        recipe_items=[{"type": "Sub-Producto", "id": recipe_b.id, "qty": 0.5}]
    )
    
    # 4. Attempt to delete "Masa Base QA" (Product B)
    # TARGET BEHAVIOR: It should raise EntityInUseError.
    with pytest.raises(EntityInUseError) as excinfo:
        cat_service.delete_product(recipe_b.id)
    
    assert "Masa Base QA" in str(excinfo.value)
    assert "Pan de Campo QA" in str(excinfo.value)
