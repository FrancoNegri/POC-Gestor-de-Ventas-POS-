import pytest
from src.models import Product
from src.services.catalog_service import CatalogService
from src.services.exceptions import CircularDependencyError

def test_add_recipe_item_circular_dependency_raises_circular_dependency_error(db_session):
    """Test that adding a circular dependency in a recipe raises a CircularDependencyError."""
    service = CatalogService(db_session)
    prod_a = Product(name="Product A")
    prod_b = Product(name="Product B")
    db_session.add_all([prod_a, prod_b])
    db_session.commit()
    
    # A -> B
    service.add_recipe_item(prod_a.id, 1, sub_product_id=prod_b.id)
    
    # B -> A (Cycle)
    with pytest.raises(CircularDependencyError) as excinfo:
        service.add_recipe_item(prod_b.id, 1, sub_product_id=prod_a.id)
    assert "Cycle detected" in str(excinfo.value)

def test_complex_nesting_cycle_detection(db_session):
    """Test cycle detection in a deeper tree: A -> B -> C -> D, then D -> B (Cycle)."""
    service = CatalogService(db_session)
    # Create products A, B, C, D
    prods = [Product(name=n) for n in ["A", "B", "C", "D"]]
    db_session.add_all(prods)
    db_session.commit()
    
    a, b, c, d = prods
    
    # Links: A -> B, B -> C, C -> D
    service.add_recipe_item(a.id, 1, sub_product_id=b.id)
    service.add_recipe_item(b.id, 1, sub_product_id=c.id)
    service.add_recipe_item(c.id, 1, sub_product_id=d.id)
    
    # D -> B (Creates cycle B-C-D-B)
    with pytest.raises(CircularDependencyError) as excinfo:
        service.add_recipe_item(d.id, 1, sub_product_id=b.id)
    assert "Cycle detected" in str(excinfo.value)
