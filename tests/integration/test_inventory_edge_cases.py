import pytest
from src.services.inventory_service import InventoryService
from src.models import Ingredient

def test_create_ingredient_success(db_session):
    """
    Caso: Crear ingrediente con cálculo automático de costo.
    """
    service = InventoryService(db_session)
    ing = service.create_ingredient(
        name="Papa", 
        unit="kg", 
        total_price=1000.0, 
        total_qty=10.0, 
        category="Verduras", 
        location="Calle 11"
    )
    
    assert ing.cost == 100.0
    assert ing.category == "Verduras"
    assert ing.location == "Calle 11"

from src.services.exceptions import ValidationError

def test_create_ingredient_zero_qty_fails(db_session):
    """
    Caso Borde: Cantidad comprada es 0 (DivisionByZero).
    """
    service = InventoryService(db_session)
    with pytest.raises(ValidationError) as exc:
        service.create_ingredient("Sal", "kg", 100, 0)
    assert "greater than 0" in str(exc.value)

def test_create_ingredient_negative_qty_fails(db_session):
    """
    Caso Borde: Cantidad comprada es negativa.
    """
    service = InventoryService(db_session)
    with pytest.raises(ValidationError) as exc:
        service.create_ingredient("Sal", "kg", 100, -5)
    assert "greater than 0" in str(exc.value)

def test_duplicate_ingredient_name_fails(db_session):
    """
    Caso: No se pueden crear dos ingredientes con el mismo nombre.
    """
    service = InventoryService(db_session)
    service.create_ingredient("Limón", "unidades", 100, 10)
    
    with pytest.raises(Exception): # IntegrityError de SQLAlchemy
        service.create_ingredient("Limón", "unidades", 200, 20)
        db_session.commit()

def test_extremely_small_cost_precision(db_session):
    """
    Caso Borde: Precios muy pequeños para validar precisión de float.
    """
    service = InventoryService(db_session)
    # 1 peso por 1000 gramos (1 gramo = 0.001 pesos)
    ing = service.create_ingredient("Esencia", "gr", 1.0, 1000.0)
    assert ing.cost == 0.001

def test_ui_logic_conversion_simulation():
    """
    E2E Lógico: Simular la conversión de texto a float que hace la UI.
    """
    # Simular inputs de texto "10,50" y "2"
    price_str = "10,50"
    qty_str = "2"
    
    # Lógica que aplicamos en src/ui/inventory.py
    price = float(price_str.replace(",", "."))
    qty = float(qty_str.replace(",", "."))
    
    assert price == 10.5
    assert qty == 2.0
    assert price / qty == 5.25
