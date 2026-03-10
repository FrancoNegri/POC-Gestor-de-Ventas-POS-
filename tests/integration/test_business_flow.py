import pytest
from src.models import Ingredient, Product, Recipe, Order, Sale, Config
from src.services.catalog_service import CatalogService
from src.services.sales_service import SalesService
from src.services.inventory_service import InventoryService

def test_full_business_workflow(db_session):
    """
    Test de Integración: Valida el flujo completo de negocio.
    1. Crear Ingredientes.
    2. Crear un Producto Intermedio (Sub-receta).
    3. Crear un Producto Final que usa el Intermedio.
    4. Realizar una venta en efectivo (con descuento).
    5. Validar que los snapshots protejan la historia ante cambios de precios.
    """
    catalog = CatalogService(db_session)
    sales = SalesService(db_session)
    inventory = InventoryService(db_session)
    
    # 1. Configuración de Descuento
    db_session.add(Config(key="cash_discount", value=0.10)) # 10% descuento
    
    # 2. Inventario
    ing_harina = Ingredient(name="Harina", unit="kg", cost=100)
    ing_dulce = Ingredient(name="Dulce de Leche", unit="kg", cost=500)
    db_session.add_all([ing_harina, ing_dulce])
    db_session.commit()
    
    # 3. Producto Intermedio: Masa (Rinde 2 unidades, Margen 1.0x, Labor 0%, Merma 0%)
    masa = Product(name="Masa Base", yield_amount=2, profit_margin=1.0, labor_cost=0.0, waste_rate=0.0, is_intermediate=True)
    db_session.add(masa)
    db_session.flush()
    catalog.add_recipe_item(masa.id, ingredient_id=ing_harina.id, quantity=1.0) # Costo total 100, unitario 50

    # 4. Producto Final: Alfajor (Rinde 1, Margen 2.0x, Labor 0%, Merma 0%)
    alfajor = Product(name="Alfajor", yield_amount=1, profit_margin=2.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add(alfajor)
    db_session.flush()
    catalog.add_recipe_item(alfajor.id, sub_product_id=masa.id, quantity=1.0) # Costo 50
    catalog.add_recipe_item(alfajor.id, ingredient_id=ing_dulce.id, quantity=0.1) # Costo 50 (500 * 0.1)
    # Costo total alfajor = 100. Precio sugerido = 200.
    
    db_session.commit()
    
    # Verificación de costos
    assert catalog.get_product_cost(alfajor.id) == 100.0
    assert catalog.get_suggested_price(alfajor.id) == 200.0
    
    # 5. Proceso de Venta (Mesa 1)
    sales.add_to_order(table_number=1, product_id=alfajor.id, quantity=2)
    sale_id = sales.close_sale(table_number=1, payment_method="Efectivo")
    
    # 6. Validaciones de la Venta
    sale = db_session.get(Sale, sale_id)
    # Precio 200 * 2 unidades = 400. Menos 10% desc = 360.
    assert sale.total_amount == 360.0
    
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    assert order.snapshot_product_name == "Alfajor"
    assert order.snapshot_unit_price == 180.0 # 200 - 10%
    assert order.snapshot_unit_cost == 100.0
    
    # 7. Integridad Histórica: Cambiar el costo de la harina no debe afectar la venta cerrada
    ing_harina.cost = 1000.0
    db_session.commit()
    
    db_session.refresh(order)
    assert order.snapshot_unit_cost == 100.0 # Se mantiene el snapshot
    assert catalog.get_product_cost(alfajor.id) == 550.0 # El costo actual sí sube (500 + 50)
