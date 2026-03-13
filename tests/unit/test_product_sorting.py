import pytest
from src.models import Product
from src.services.catalog_service import CatalogService

def test_product_sorting_by_display_order(db_session):
    """
    Test that products are sorted by display_order, then by name.
    """
    service = CatalogService(db_session)
    
    # Create products out of order
    p3 = Product(name="C", display_order=3)
    p1 = Product(name="A", display_order=1)
    p2 = Product(name="B", display_order=2)
    p4 = Product(name="D", display_order=3) # Same as C, should sort by name
    
    db_session.add_all([p3, p1, p2, p4])
    db_session.commit()
    
    products = service.get_all_active_products()
    
    # Expected order: A (1), B (2), C (3), D (3)
    assert products[0].name == "A"
    assert products[1].name == "B"
    assert products[2].name == "C"
    assert products[3].name == "D"

def test_product_sorting_with_default_order(db_session):
    """
    Test that products with default display_order (9999) appear at the end.
    """
    service = CatalogService(db_session)
    
    p_last = Product(name="Z", display_order=9999)
    p_first = Product(name="M", display_order=1)
    p_middle = Product(name="X", display_order=50)
    
    db_session.add_all([p_last, p_first, p_middle])
    db_session.commit()
    
    products = service.get_all_active_products()
    
    assert products[0].name == "M"
    assert products[1].name == "X"
    assert products[2].name == "Z"
