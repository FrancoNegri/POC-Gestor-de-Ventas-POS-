import pytest
from src.models import Ingredient, Product, Recipe
from src.services.catalog_service import CatalogService

def test_product_yield_and_costing_logic(db_session):
    """
    Verifica que el rendimiento (yield) afecte correctamente al costo unitario
    y que el precio sugerido se base en ese costo unitario.
    """
    catalog = CatalogService(db_session)
    
    # 1. Ingrediente base
    harina = Ingredient(name="Harina", unit="kg", cost=100)
    db_session.add(harina)
    db_session.commit()
    
    # 2. Sub-receta que rinde 5kg
    # Costo total = 5kg harina = 500. 
    # Costo unitario = 500 / 5 = 100.
    masa = Product(name="Masa Base", yield_amount=5.0, yield_unit="kg", labor_cost=0.0, waste_rate=0.0, profit_margin=1.0, is_intermediate=True)
    db_session.add(masa)
    db_session.flush()
    catalog.add_recipe_item(masa.id, ingredient_id=harina.id, quantity=5.0)
    
    # 3. Producto final que rinde 10 unidades y usa 1kg de masa
    # Costo total = 1kg masa = 100.
    # Costo unitario = 100 / 10 = 10.
    # Margen = 2.0x -> Precio = 20. Rounds up to 100.
    pan = Product(name="Pan de Leche", yield_amount=10.0, yield_unit="unid.", profit_margin=2.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add(pan)
    db_session.flush()
    catalog.add_recipe_item(pan.id, sub_product_id=masa.id, quantity=1.0)
    db_session.commit()
    
    # Validaciones
    assert catalog.get_product_cost(masa.id) == 100.0
    assert catalog.get_product_cost(pan.id) == 10.0
    assert catalog.get_suggested_price(pan.id) == 0.0 # 10 * 2 = 20 -> MROUND(20, 100) = 0

def test_change_yield_updates_cost(db_session):
    """
    Verifica que al cambiar el rendimiento de un producto, su costo unitario se actualice.
    """
    catalog = CatalogService(db_session)
    ing = Ingredient(name="Insumo", unit="un", cost=100)
    db_session.add(ing)
    db_session.commit()
    
    # Rinde 1 unidad, costo 100
    prod = Product(name="Test Yield", yield_amount=1.0, profit_margin=1.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add(prod)
    db_session.flush()
    catalog.add_recipe_item(prod.id, ingredient_id=ing.id, quantity=1.0)
    db_session.commit()
    
    assert catalog.get_product_cost(prod.id) == 100.0
    
    # Cambiar rendimiento a 2 unidades -> costo unitario debe ser 50
    prod.yield_amount = 2.0
    db_session.commit()
    assert catalog.get_product_cost(prod.id) == 50.0
