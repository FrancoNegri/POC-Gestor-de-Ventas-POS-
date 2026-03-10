import pytest
from src.models import Ingredient, Product, Recipe
from src.services.catalog_service import CatalogService
from src.services.exceptions import CircularDependencyError

def test_calculate_simple_product_cost(db_session):
    """
    Caso: Producto con 2 ingredientes base.
    """
    service = CatalogService(db_session)
    ing1 = Ingredient(name="Harina", unit="kg", cost=100)
    ing2 = Ingredient(name="Azúcar", unit="kg", cost=200)
    db_session.add_all([ing1, ing2])
    db_session.commit()
    
    # Margin = 1.5x (multiplier), Labor=0, Waste=0
    prod = Product(name="Galleta Simple", yield_amount=1, profit_margin=1.5, labor_cost=0.0, waste_rate=0.0)
    db_session.add(prod)
    db_session.flush()
    
    # Receta: 0.5kg harina + 0.1kg azúcar = 50 + 20 = 70 costo
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing1.id, quantity=0.5))
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing2.id, quantity=0.1))
    db_session.commit()
    
    cost = service.get_product_cost(prod.id)
    assert cost == 70.0
    
    # Precio sugerido: 70 * 1.5 = 105 -> MROUND(105, 100) = 100
    price = service.get_suggested_price(prod.id)
    assert price == 100.0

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

def test_get_recipe_breakdown(db_session):
    """Test that recipe breakdown returns correct itemized costs."""
    service = CatalogService(db_session)
    ing = Ingredient(name="Sugar", unit="kg", cost=100)
    db_session.add(ing)
    db_session.commit()
    
    # Sub-recipe: Base (yields 1) using 0.5kg sugar
    base = service.create_product_with_recipe(
        "Base", 1.0, "kg", 1.0, True, 
        [{"type": "Ingrediente", "id": ing.id, "qty": 0.5}],
        labor_cost=0.0, waste_rate=0.0
    )
    
    # Final product: Cake using 1 unit of base and 0.1kg sugar
    cake = service.create_product_with_recipe(
        "Cake", 1.0, "unid.", 1.0, False,
        [
            {"type": "Sub-Producto", "id": base.id, "qty": 1.0},
            {"type": "Ingrediente", "id": ing.id, "qty": 0.1}
        ],
        labor_cost=0.0, waste_rate=0.0
    )
    
    breakdown = service.get_recipe_breakdown(cake.id)
    assert len(breakdown) == 2
    # Item 1: Sub-product Base. Unit cost 50. Subtotal 50.
    assert breakdown[0]["name"] == "Base"
    assert breakdown[0]["unit_cost"] == 50.0
    assert breakdown[0]["subtotal"] == 50.0
    
    # Item 2: Ingredient Sugar. Unit cost 100. Subtotal 10.
    assert breakdown[1]["name"] == "Sugar"
    assert breakdown[1]["unit_cost"] == 100.0
    assert breakdown[1]["subtotal"] == 10.0
    assert "id" in breakdown[0]

def test_remove_recipe_item(db_session):
    """Test that removing an item updates the total cost correctly."""
    service = CatalogService(db_session)
    ing1 = Ingredient(name="I1", unit="u", cost=10)
    ing2 = Ingredient(name="I2", unit="u", cost=20)
    db_session.add_all([ing1, ing2])
    db_session.commit()
    
    p = service.create_product_with_recipe("P", 1.0, "u", 1.0, False, [
        {"type": "Ingrediente", "id": ing1.id, "qty": 1},
        {"type": "Ingrediente", "id": ing2.id, "qty": 1}
    ], labor_cost=0.0, waste_rate=0.0)
    
    # Initial cost = 30
    assert service.get_product_cost(p.id) == 30.0
    
    # Get recipe ID for ing2
    breakdown = service.get_recipe_breakdown(p.id)
    rid2 = next(item["id"] for item in breakdown if item["name"] == "I2")
    
    # Remove ing2
    service.remove_recipe_item(rid2)
    
    # New cost = 10
    assert service.get_product_cost(p.id) == 10.0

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
    service.add_recipe_item(prod_a.id, 1, sub_product_id=prod_b.id)
    
    # Intentar B -> A debe fallar
    with pytest.raises(CircularDependencyError) as excinfo:
        service.add_recipe_item(prod_b.id, 1, sub_product_id=prod_a.id)
    assert "Cycle detected" in str(excinfo.value)
