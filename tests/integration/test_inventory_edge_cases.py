import pytest
from src.services.inventory_service import InventoryService
from src.models import Ingredient, Product
from src.services.exceptions import ValidationError
from sqlalchemy.exc import IntegrityError

def test_inv_edge_name_conflict(db_session):
    """
    EC-INV-01: Updating an ingredient to a name that already exists.
    """
    service = InventoryService(db_session)
    service.create_ingredient("Flour A", "kg", 100.0, 1.0)
    ing_b = service.create_ingredient("Flour B", "kg", 100.0, 1.0)
    
    # Try to rename B to A
    with pytest.raises(IntegrityError):
        service.update_ingredient(ing_b.id, name="Flour A")
        db_session.commit()

def test_inv_edge_small_cost_precision(db_session):
    """
    EC-INV-02: Very small costs (cent precision).
    """
    service = InventoryService(db_session)
    # 1000 units for $1.50 -> 0.0015 unit cost
    ing = service.create_ingredient("Salt", "gr", 1.50, 1000.0)
    
    assert ing.cost == 0.0015
    
    # Update to even smaller
    service.update_ingredient(ing.id, cost=0.00001)
    db_session.refresh(ing)
    assert ing.cost == 0.00001

def test_inv_edge_soft_delete_name_reuse(db_session):
    """
    EC-INV-03: Can we create a new ingredient with the same name as a soft-deleted one?
    Currently, the UNIQUE constraint on name might block this if not handled.
    """
    service = InventoryService(db_session)
    ing = service.create_ingredient("Old Insumo", "kg", 100.0, 1.0)
    service.delete_ingredient(ing.id)
    
    # Try to create new with same name
    # This WILL fail if the DB constraint is just UNIQUE(name) 
    # and soft-deleted items are still in the table.
    # Documentation check: If it fails, we know the limitation.
    with pytest.raises(IntegrityError):
        service.create_ingredient("Old Insumo", "kg", 50.0, 1.0)

def test_prc_edge_zero_values(db_session):
    """
    EC-PRC-03: Product with zero cost or zero margin.
    """
    from src.services.catalog_service import CatalogService
    cat = CatalogService(db_session)
    
    # 1. Zero Cost Product
    prod_free = Product(name="Free Sample", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add(prod_free)
    db_session.commit()
    # Cost 0 * Margin 2 = 0
    assert cat.get_suggested_price(prod_free.id) == 0.0
    
    # 2. Zero Margin Multiplier
    prod_no_margin = Product(name="No Profit", profit_margin=0.0, labor_cost=0.0, waste_rate=0.0)
    ing = Ingredient(name="Base Item", unit="u", cost=100.0)
    db_session.add_all([prod_no_margin, ing])
    db_session.commit()
    cat.add_recipe_item(prod_no_margin.id, ingredient_id=ing.id, quantity=1.0)
    
    # Cost 100 * Margin 0 = 0
    assert cat.get_suggested_price(prod_no_margin.id) == 0.0

def test_cat_deep_circular_dependency(db_session):
    """
    EC-CAT-06: A -> B -> C -> A
    """
    from src.services.catalog_service import CatalogService
    from src.services.exceptions import CircularDependencyError
    cat = CatalogService(db_session)
    
    p1 = Product(name="A")
    p2 = Product(name="B")
    p3 = Product(name="C")
    db_session.add_all([p1, p2, p3])
    db_session.commit()
    
    cat.add_recipe_item(p1.id, sub_product_id=p2.id, quantity=1)
    cat.add_recipe_item(p2.id, sub_product_id=p3.id, quantity=1)
    
    with pytest.raises(CircularDependencyError):
        cat.add_recipe_item(p3.id, sub_product_id=p1.id, quantity=1)
