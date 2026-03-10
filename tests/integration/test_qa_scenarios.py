import pytest
from src.models import Product, Ingredient, Order, Sale
from src.services.catalog_service import CatalogService
from src.services.sales_service import SalesService
from src.services.exceptions import ValidationError

def test_pos_invalid_quantity_pos_01(db_session):
    """
    Scenario POS-01: Adding items with quantity <= 0.
    """
    sales = SalesService(db_session)
    prod = Product(name="Test", yield_amount=1.0)
    db_session.add(prod)
    db_session.commit()
    
    with pytest.raises(ValidationError) as exc:
        sales.add_to_order(table_number=1, product_id=prod.id, quantity=0)
    assert "Quantity must be greater than 0" in str(exc.value)
    
    with pytest.raises(ValidationError) as exc:
        sales.add_to_order(table_number=1, product_id=prod.id, quantity=-5)
    assert "Quantity must be greater than 0" in str(exc.value)

def test_cat_yield_boundary_cat_03(db_session):
    """
    Scenario CAT-03: Sets 'Rendimiento' to 0.
    """
    catalog = CatalogService(db_session)
    
    with pytest.raises(ValidationError) as exc:
        catalog.create_product_with_recipe(
            name="Zero Yield", yield_amount=0, yield_unit="unid.",
            profit_margin=1.0, is_intermediate=False, recipe_items=[]
        )
    assert "Yield amount must be greater than 0" in str(exc.value)

def test_cat_naming_collision_cat_05(db_session):
    """
    Scenario CAT-05: Naming Collisions.
    """
    catalog = CatalogService(db_session)
    catalog.create_product_with_recipe(
        name="Unique Name", yield_amount=1, yield_unit="unid.",
        profit_margin=1.0, is_intermediate=False, recipe_items=[]
    )
    
    with pytest.raises(ValidationError) as exc:
        catalog.create_product_with_recipe(
            name="Unique Name", yield_amount=1, yield_unit="unid.",
            profit_margin=1.0, is_intermediate=False, recipe_items=[]
        )
    assert "already exists" in str(exc.value)

def test_his_sale_reopening_his_03(db_session):
    """
    Scenario HIS-03: Sale Reopening.
    Verifies that anulling a sale restores orders and deletes the sale record.
    """
    catalog = CatalogService(db_session)
    sales = SalesService(db_session)
    
    prod = Product(name="Bread", yield_amount=1, profit_margin=1.0, labor_cost=0.0)
    db_session.add(prod)
    db_session.commit()
    
    # 1. Create Sale
    sales.add_to_order(table_number=5, product_id=prod.id, quantity=2)
    sale_id = sales.close_sale(table_number=5, payment_method="Tarjeta")
    
    # Verify sale exists
    assert db_session.get(Sale, sale_id) is not None
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    assert order.is_closed == 1
    
    # 2. Reopen (Anull) Sale
    success = sales.reopen_sale(sale_id)
    assert success is True
    
    # 3. Verify
    # Sale should be deleted
    assert db_session.get(Sale, sale_id) is None
    # Order should be open again and unlinked
    db_session.refresh(order)
    assert order.is_closed == 0
    assert order.sale_id is None
    assert order.snapshot_unit_price is None
