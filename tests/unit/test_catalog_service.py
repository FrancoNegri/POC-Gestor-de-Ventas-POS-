import pytest
from src.models import Ingredient, Product, Recipe
# Asumimos que existirá un CatalogService
from src.services.catalog_service import CatalogService

def test_calculate_simple_product_cost(db_session):
    """
    Caso: Producto con 2 ingredientes base.
    """
    service = CatalogService(db_session)
    ing1 = Ingredient(name="Harina", unit="kg", cost=100)
    ing2 = Ingredient(name="Azúcar", unit="kg", cost=200)
    db_session.add_all([ing1, ing2])
    db_session.commit()
    
    prod = Product(name="Galleta Simple", yield_amount=1, profit_margin=0.5)
    db_session.add(prod)
    db_session.flush()
    
    # Receta: 0.5kg harina + 0.1kg azúcar = 50 + 20 = 70 costo
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing1.id, quantity=0.5))
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing2.id, quantity=0.1))
    db_session.commit()
    
    cost = service.get_product_cost(prod.id)
    assert cost == 70.0
    
    # Precio sugerido: 70 * (1 + 0.5) = 105
    price = service.get_suggested_price(prod.id)
    assert price == 105.0

def test_nested_recipe_cost(db_session):
    """
    Caso: El Producto A usa al Producto B como ingrediente.
    """
    service = CatalogService(db_session)
    # 1. Sub-receta (Relleno)
    ing = Ingredient(name="Dulce de Leche", unit="kg", cost=500)
    db_session.add(ing)
    db_session.commit()
    
    relleno = Product(name="Relleno Especial", yield_amount=1, is_intermediate=True)
    db_session.add(relleno)
    db_session.flush()
    db_session.add(Recipe(product_id=relleno.id, ingredient_id=ing.id, quantity=0.2)) # Costo = 100
    
    # 2. Producto Final (Alfajor)
    alfajor = Product(name="Alfajor", yield_amount=1)
    db_session.add(alfajor)
    db_session.flush()
    # Usa 1 unidad de relleno
    db_session.add(Recipe(product_id=alfajor.id, sub_product_id=relleno.id, quantity=1))
    db_session.commit()
    
    assert service.get_product_cost(alfajor.id) == 100.0

def test_yield_impact_on_cost(db_session):
    """
    Caso: Receta rinde múltiples unidades. Costo unitario = CostoTotal / Rendimiento.
    """
    service = CatalogService(db_session)
    ing = Ingredient(name="Masa", unit="kg", cost=1000)
    db_session.add(ing)
    
    # Receta rinde 10 unidades
    prod = Product(name="Pan", yield_amount=10)
    db_session.add(prod)
    db_session.flush()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1)) # 1kg masa para 10 panes
    db_session.commit()
    
    # Costo por unidad: 1000 / 10 = 100
    assert service.get_product_cost(prod.id) == 100.0

def test_prevent_circular_dependency(db_session):
    """
    Caso Borde: A depende de B y B depende de A.
    """
    service = CatalogService(db_session)
    prod_a = Product(name="Producto A")
    prod_b = Product(name="Producto B")
    db_session.add_all([prod_a, prod_b])
    db_session.commit()
    
    # A -> B
    service.add_recipe_item(prod_a.id, sub_product_id=prod_b.id, quantity=1)
    
    # Intentar B -> A debe fallar
    with pytest.raises(Exception) as excinfo: # Asumimos una excepción custom como CircularDependencyError
        service.add_recipe_item(prod_b.id, sub_product_id=prod_a.id, quantity=1)
    assert "Ciclo detectado" in str(excinfo.value)
