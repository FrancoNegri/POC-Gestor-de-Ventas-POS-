import pytest
from src.models import Ingredient, Product, Recipe, Order, Sale, Config
from src.services.sales_service import SalesService
from src.services.catalog_service import CatalogService

def test_close_sale_with_snapshots(db_session):
    """
    Verifica que al cerrar una venta se guarden los snapshots de precio y costo.
    """
    sales_service = SalesService(db_session)
    # Setup
    ing = Ingredient(name="Harina", unit="kg", cost=100)
    # Price = Cost * 2 = 200
    prod = Product(name="Pan", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0) 
    db_session.add_all([ing, prod])
    db_session.commit()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1))
    db_session.commit()
    
    sales_service.add_to_order(1, prod.id, 1)
    sale_id = sales_service.close_sale(1, "Tarjeta")
    
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    assert order.snapshot_product_name == "Pan"
    assert order.snapshot_unit_price == 200.0
    assert order.snapshot_unit_cost == 100.0

def test_add_and_remove_from_order(db_session):
    """
    Prueba básica de agregar y quitar items de una mesa.
    """
    sales_service = SalesService(db_session)
    prod = Product(name="Factura", profit_margin=1.0, waste_rate=0.0)
    db_session.add(prod)
    db_session.commit()
    order_id = sales_service.add_to_order(1, prod.id, 1)
    
    order = db_session.get(Order, order_id)
    assert order is not None
    assert order.table_number == 1
    
    sales_service.remove_from_order(order_id)
    
    order = db_session.get(Order, order_id)
    assert order is None

def test_reopen_closed_sale(db_session):
    """
    Caso: Se cobra por error y se quiere reabrir la mesa.
    """
    sales_service = SalesService(db_session)
    # Crear venta cerrada
    prod = Product(name="Test", profit_margin=1.0, waste_rate=0.0)
    db_session.add(prod)
    db_session.commit()
    sales_service.add_to_order(1, prod.id, 1)
    sale_id = sales_service.close_sale(1, "Tarjeta")
    
    # Reabrir
    sales_service.reopen_sale(sale_id)
    
    # La venta no debe existir
    sale = db_session.get(Sale, sale_id)
    assert sale is None
    
    # La orden debe estar abierta (is_closed=0)
    open_orders = sales_service.get_open_orders()
    assert len(open_orders) == 1
    assert open_orders[0].table_number == 1
    assert open_orders[0].sale_id is None

def test_dynamic_cash_discount(db_session):
    """
    Verifica que el descuento se tome de la configuración en BD.
    """
    sales_service = SalesService(db_session)
    # Setup
    ing = Ingredient(name="Harina", unit="kg", cost=100)
    # Price base = 100 * 2.0 = 200
    prod = Product(name="Pan", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0) 
    db_session.add_all([ing, prod])
    db_session.commit()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1))
    
    # Configurar descuento del 20% (0.2)
    config = Config(key="cash_discount", value=0.2)
    db_session.add(config)
    db_session.commit()
    
    # Venta
    sales_service.add_to_order(1, prod.id, 1)
    sale_id = sales_service.close_sale(1, "Efectivo")
    
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    # 200 * (1 - 0.2) = 160
    assert order.snapshot_unit_price == 160.0

def test_extra_manual_discount(db_session):
    """
    Verifica que el descuento manual extra se sume al descuento por efectivo.
    """
    sales_service = SalesService(db_session)
    ing = Ingredient(name="Insumo", unit="u", cost=100)
    prod = Product(name="Prod", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0) # Precio 200
    db_session.add_all([ing, prod])
    db_session.commit()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1))
    
    # 10% Cash + 5% Extra = 15% Total
    sales_service.add_to_order(1, prod.id, 1)
    # Default cash discount is 0.1 (10%)
    sale_id = sales_service.close_sale(1, "Efectivo", extra_discount_pct=5)
    
    sale = db_session.get(Sale, sale_id)
    assert sale.extra_discount == 5
    # 200 * (1 - 0.15) = 170
    assert sale.total_amount == 170.0
    
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    assert order.snapshot_unit_price == 170.0
