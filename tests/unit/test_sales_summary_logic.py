import pytest
from src.services.sales_service import SalesService
from src.models import Ingredient, Product, Recipe, Config

def test_sales_summary_with_multi_payment(db_session):
    """
    Verifica que el resumen de ventas agrupe correctamente por método de pago.
    """
    sales_service = SalesService(db_session)
    
    # Setup
    ing = Ingredient(name="Harina", unit="kg", cost=100)
    # Price = 100 * 2 = 200. Profit = 100.
    prod = Product(name="Pan", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add_all([ing, prod])
    db_session.commit()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1))
    db_session.commit()
    
    # 1. Venta Efectivo (con 10% desc por defecto)
    # Total = 200 * 0.9 = 180. Profit = 180 - 100 = 80.
    sales_service.add_to_order(1, prod.id, 1)
    sales_service.close_sale(1, "Efectivo")
    
    # 2. Venta Tarjeta
    # Total = 200. Profit = 200 - 100 = 100.
    sales_service.add_to_order(2, prod.id, 1)
    sales_service.close_sale(2, "Tarjeta")
    
    summary = sales_service.get_sales_summary()
    
    assert summary["total_revenue"] == 380.0
    assert summary["cash_total"] == 180.0
    assert summary["digital_total"] == 200.0
    assert summary["total_profit"] == 180.0
