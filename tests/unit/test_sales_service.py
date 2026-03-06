import pytest
from src.models import Ingredient, Product, Recipe, Order, Sale, Config
from src.services.sales_service import SalesService
from src.services.catalog_service import CatalogService

def test_close_sale_with_snapshots(db_session):
    """
    Verifica que al cobrar, se guarden el nombre, precio y costo del momento.
    """
    sales_service = SalesService(db_session)
    catalog_service = CatalogService(db_session)
    
    # 1. Setup Producto con Receta
    ing = Ingredient(name="Trigo", unit="kg", cost=100)
    prod = Product(name="Pan Blanco", profit_margin=1.0) # Precio esperado = 200
    db_session.add_all([ing, prod])
    db_session.commit()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1))
    db_session.commit()
    
    # 2. Abrir Pedido
    sales_service.add_to_order(table_number=5, product_id=prod.id, quantity=2)
    
    # 3. Cobrar Venta (Efectivo)
    # Suponemos un descuento del 10% en efectivo
    db_session.add(Config(key="cash_discount", value=0.1))
    db_session.commit()
    
    sale_id = sales_service.close_sale(table_number=5, payment_method="Efectivo")
    
    # 4. Validar Snapshot en el Order
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    assert order.snapshot_product_name == "Pan Blanco"
    assert order.snapshot_unit_cost == 100.0
    # Precio base 200 - 10% desc = 180
    assert order.snapshot_unit_price == 180.0
    
    # 5. Cambiar precio del producto NO debe afectar al snapshot
    prod.profit_margin = 10.0 # Subimos el precio
    db_session.commit()
    
    # Recargar de BD
    db_session.refresh(order)
    assert order.snapshot_unit_price == 180.0

def test_reopen_closed_sale(db_session):
    """
    Caso: Se cobra por error y se quiere reabrir la mesa.
    """
    sales_service = SalesService(db_session)
    # Crear venta cerrada
    prod = Product(name="Test", profit_margin=1)
    db_session.add(prod)
    db_session.commit()
    sales_service.add_to_order(1, prod.id, 1)
    sale_id = sales_service.close_sale(1, "Tarjeta")
    
    # Reabrir
    sales_service.reopen_sale(sale_id)
    
    # Validar
    sale = db_session.get(Sale, sale_id)
    assert sale is None # Venta borrada
    
    orders = db_session.query(Order).filter_by(table_number=1, is_closed=0).all()
    assert len(orders) == 1
    assert orders[0].sale_id is None

def test_remove_item_from_open_order(db_session):
    """
    Caso: Eliminar un producto de una mesa antes de cobrar.
    """
    sales_service = SalesService(db_session)
    prod = Product(name="Test", profit_margin=1)
    db_session.add(prod)
    db_session.commit()
    order_id = sales_service.add_to_order(1, prod.id, 1)
    
    sales_service.remove_from_order(order_id)
    
    order = db_session.get(Order, order_id)
    assert order is None
