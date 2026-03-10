import pytest
from src.services.sales_service import SalesService
from src.services.config_service import ConfigService
from src.models import Ingredient, Product, Recipe, Order, Sale, Config

def test_config_change_does_not_affect_history(db_session):
    """
    EC-CFG-03: Retroactive Integrity
    Verify that changing the discount today does not change yesterday's sales total.
    """
    sales_service = SalesService(db_session)
    config_service = ConfigService(db_session)
    
    # 1. Setup - 10% discount
    # Price Formula = ceil((Cost * (1 + Labor + Merma)) * Margin / 100) * 100
    # Cost = 100. Let's use Margin = 2.0 and Labor = 0.0, Merma = 0.0 -> Raw Price = 200.
    # Rounds to 200.
    config_service.set_config("cash_discount", 0.1)
    ing = Ingredient(name="Flour_Hist", unit="kg", cost=100)
    prod = Product(name="Bread_Hist", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0) 
    db_session.add_all([ing, prod])
    db_session.commit()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1))
    db_session.commit()
    
    # 2. Sale 1 (10% discount)
    sales_service.add_to_order(1, prod.id, 1)
    sale_id_1 = sales_service.close_sale(1, "Efectivo")
    sale_1 = db_session.get(Sale, sale_id_1)
    # 200 * 0.9 = 180
    assert sale_1.total_amount == 180.0
    
    # 3. Change Config to 50% discount
    config_service.set_config("cash_discount", 0.5)
    
    # 4. Sale 2 (50% discount)
    sales_service.add_to_order(2, prod.id, 1)
    sale_id_2 = sales_service.close_sale(2, "Efectivo")
    sale_2 = db_session.get(Sale, sale_id_2)
    # 200 * 0.5 = 100
    assert sale_2.total_amount == 100.0
    
    # 5. CRITICAL: Sale 1 must still be 180.0
    db_session.refresh(sale_1)
    assert sale_1.total_amount == 180.0

def test_precision_rounding_in_snapshots(db_session):
    """
    EC-CFG-04: Precision & Rounding
    Verify that we handle rounding correctly in snapshots.
    """
    sales_service = SalesService(db_session)
    config_service = ConfigService(db_session)
    
    # 10% cash discount
    config_service.set_config("cash_discount", 0.1)
    ing = Ingredient(name="Expensive_Prec", unit="unid", cost=333.33)
    prod = Product(name="Luxury_Prec", profit_margin=1.0, labor_cost=0.0, waste_rate=0.0) 
    db_session.add_all([ing, prod])
    db_session.commit()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1))
    db_session.commit()
    
    sales_service.add_to_order(1, prod.id, 1)
    sale_id = sales_service.close_sale(1, "Efectivo")
    
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    # Cost = 333.33. Labor=0, Merma=0, Margin=1.0 -> Raw Price = 333.33
    # Suggested Price (MROUND 100) = 300.0
    # Cash Sale (10% off 300.0) = 270.0
    assert order.snapshot_unit_price == 270.0

def test_discount_impact_on_profit_summary(db_session):
    """
    Verifies that the summary logic correctly handles discounted profits.
    """
    sales_service = SalesService(db_session)
    config_service = ConfigService(db_session)
    
    # Product: Cost 100, Price 200, Margin 2.0.
    ing = Ingredient(name="Flour_Summ", unit="kg", cost=100)
    prod = Product(name="Bread_Summ", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0) 
    db_session.add_all([ing, prod])
    db_session.commit()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1))
    db_session.commit()
    
    # Case A: No Discount (Tarjeta)
    # Price = 200. Profit should be 200 - 100 = 100
    sales_service.add_to_order(1, prod.id, 1)
    sales_service.close_sale(1, "Tarjeta")
    
    # Case B: 20% Discount (Efectivo)
    # Price = 200. Cash Price = 200 * 0.8 = 160. Profit = 160 - 100 = 60.
    config_service.set_config("cash_discount", 0.2)
    sales_service.add_to_order(2, prod.id, 1)
    sales_service.close_sale(2, "Efectivo")
    
    summary = sales_service.get_sales_summary()
    # Total Profit: 100 (Sale A) + 60 (Sale B) = 160
    assert summary["total_profit"] == 160.0
    # Digital Total: 200
    assert summary["digital_total"] == 200.0
    # Cash Total: 160
    assert summary["cash_total"] == 160.0
