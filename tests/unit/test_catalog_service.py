import pytest
from src.models import Ingredient, Product, Recipe
from src.services.catalog_service import CatalogService
from src.services.exceptions import CircularDependencyError

def test_calculate_simple_product_cost(db_session):
    """
    Case: Product with 2 base ingredients.
    """
    service = CatalogService(db_session)
    ing1 = Ingredient(name="Flour", unit="kg", cost=100)
    ing2 = Ingredient(name="Sugar", unit="kg", cost=200)
    db_session.add_all([ing1, ing2])
    db_session.commit()
    
    # Margin = 1.5x (multiplier), Labor=0, Waste=0
    prod = Product(name="Simple Cookie", yield_amount=1, profit_margin=1.5, labor_cost=0.0, waste_rate=0.0)
    db_session.add(prod)
    db_session.flush()
    
    # Recipe: 0.5kg flour + 0.1kg sugar = 50 + 20 = 70 cost
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing1.id, quantity=0.5))
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing2.id, quantity=0.1))
    db_session.commit()
    
    cost = service.get_product_cost(prod.id)
    assert cost == 70.0
    
    # Suggested price: 70 * 1.5 = 105 -> MROUND(105, 100) = 100
    price = service.get_suggested_price(prod.id)
    assert price == 100.0

def test_nested_recipe_cost(db_session):
    """
    Case: Product A uses Product B as an ingredient.
    """
    service = CatalogService(db_session)
    # 1. Sub-recipe (Filling)
    ing = Ingredient(name="Dulce de Leche", unit="kg", cost=500)
    db_session.add(ing)
    db_session.commit()
    
    filling = Product(name="Special Filling", yield_amount=1, is_intermediate=True)
    db_session.add(filling)
    db_session.flush()
    db_session.add(Recipe(product_id=filling.id, ingredient_id=ing.id, quantity=0.2)) # Cost = 100
    
    # 2. Final product (Sandwich Cookie)
    cookie = Product(name="Sandwich Cookie", yield_amount=1)
    db_session.add(cookie)
    db_session.flush()
    # Uses 1 unit of filling
    db_session.add(Recipe(product_id=cookie.id, sub_product_id=filling.id, quantity=1))
    db_session.commit()
    
    assert service.get_product_cost(cookie.id) == 100.0

def test_yield_impact_on_cost(db_session):
    """
    Case: Recipe yields multiple units. Unit cost = TotalCost / Yield.
    """
    service = CatalogService(db_session)
    ing = Ingredient(name="Dough", unit="kg", cost=1000)
    db_session.add(ing)
    
    # Recipe yields 10 units
    prod = Product(name="Bread", yield_amount=10)
    db_session.add(prod)
    db_session.flush()
    db_session.add(Recipe(product_id=prod.id, ingredient_id=ing.id, quantity=1)) # 1kg of dough for 10 loaves
    db_session.commit()
    
    # Cost per unit: 1000 / 10 = 100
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
        [{"type": "Ingredient", "id": ing.id, "qty": 0.5}],
        labor_cost=0.0, waste_rate=0.0
    )
    
    # Final product: Cake using 1 unit of base and 0.1kg sugar
    cake = service.create_product_with_recipe(
        "Cake", 1.0, "pc.", 1.0, False,
        [
            {"type": "Sub-Product", "id": base.id, "qty": 1.0},
            {"type": "Ingredient", "id": ing.id, "qty": 0.1}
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
        {"type": "Ingredient", "id": ing1.id, "qty": 1},
        {"type": "Ingredient", "id": ing2.id, "qty": 1}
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
    Edge case: A depends on B and B depends on A.
    """
    service = CatalogService(db_session)
    prod_a = Product(name="Product A")
    prod_b = Product(name="Product B")
    db_session.add_all([prod_a, prod_b])
    db_session.commit()
    
    # A -> B
    service.add_recipe_item(prod_a.id, 1, sub_product_id=prod_b.id)
    
    # Attempting B -> A must fail
    with pytest.raises(CircularDependencyError) as excinfo:
        service.add_recipe_item(prod_b.id, 1, sub_product_id=prod_a.id)
    assert "Cycle detected" in str(excinfo.value)
