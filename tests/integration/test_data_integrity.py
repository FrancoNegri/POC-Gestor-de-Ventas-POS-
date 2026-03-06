import pytest
from src.models import Ingredient, Product, Recipe, Order
from src.services.catalog_service import CatalogService
from src.services.sales_service import SalesService

def test_full_product_creation_and_costing(db_session):
    """
    Simula el flujo de la UI: Crear ingredientes -> Crear producto con receta -> Validar costo.
    Asegura que los valores float (como los que vienen de los text_inputs) se procesan bien.
    """
    catalog_service = CatalogService(db_session)
    
    # 1. Simular carga de ingredientes (como vendrían de text_input)
    harina = Ingredient(name="Harina", unit="kg", cost=float("500.50"))
    huevo = Ingredient(name="Huevo", unit="unidades", cost=float("120.00"))
    db_session.add_all([harina, huevo])
    db_session.commit()
    
    # 2. Simular creación de producto con receta (Masa Base)
    # p_yield = 2.0, p_margin = 0.5 (50%)
    masa_base = Product(name="Masa Base", yield_amount=2.0, profit_margin=0.5, is_intermediate=True)
    db_session.add(masa_base)
    db_session.flush()
    
    # Agregar items a la receta
    catalog_service.add_recipe_item(masa_base.id, quantity=1.0, ingredient_id=harina.id)
    catalog_service.add_recipe_item(masa_base.id, quantity=6.0, ingredient_id=huevo.id)
    db_session.commit()
    
    # 3. Validar Cálculos
    # Costo total receta = (1 * 500.50) + (6 * 120) = 500.50 + 720 = 1220.50
    # Costo unitario (yield=2) = 1220.50 / 2 = 610.25
    expected_cost = 610.25
    actual_cost = catalog_service.get_product_cost(masa_base.id)
    assert actual_cost == expected_cost
    
    # Precio Sugerido = 610.25 * (1 + 0.5) = 915.375 -> 915.38
    expected_price = 915.375
    actual_price = catalog_service.get_suggested_price(masa_base.id)
    assert actual_price == expected_price

def test_sale_with_manual_quantity_input(db_session):
    """
    Simula una venta donde la cantidad viene de un input de texto.
    """
    sales_service = SalesService(db_session)
    prod = Product(name="Pan", profit_margin=1.0) # Precio sugerido 0 si no hay costo, pero para el test...
    db_session.add(prod)
    db_session.commit()
    
    # Simular entrada de texto "3"
    qty_input = "3"
    qty = int(qty_input)
    
    order_id = sales_service.add_to_order(table_number=1, product_id=prod.id, quantity=qty)
    
    order = db_session.get(Order, order_id)
    assert order.quantity == 3
