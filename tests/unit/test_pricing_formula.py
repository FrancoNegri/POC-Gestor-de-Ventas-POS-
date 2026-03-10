import pytest
from src.models import Product, Ingredient
from src.services.catalog_service import CatalogService

def test_new_suggested_price_formula(db_session):
    """
    Verifies Price = MROUND((Cost * (1+Labor+Merma)) * Margin, 100)
    """
    catalog = CatalogService(db_session)
    
    # 1. Setup: Ingredient with cost 100
    ing = Ingredient(name="Base", unit="unid.", cost=100.0)
    db_session.add(ing)
    db_session.commit()
    
    # 2. Setup: Product using 1 unit of 'Base', yield 1.
    # Unit Cost = 100.
    # Labor = 0.85 (85%)
    # Merma = 0.1 (10%)
    # Cost with extras = 100 * (1 + 0.85 + 0.1) = 195
    # Margin Multiplier = 3.45 
    # Raw Price = 195 * 3.45 = 672.75
    # Expected Final Price = MROUND(672.75, 100) = 700.0
    prod = catalog.create_product_with_recipe(
        "Formula Test", 1.0, "unid.", 3.45, False, 
        [{"type": "Ingrediente", "id": ing.id, "qty": 1.0}],
        labor_cost=0.85,
        waste_rate=0.1
    )
    
    price = catalog.get_suggested_price(prod.id)
    assert price == 700.0
    
    # 3. Test changing margin
    # Margin = 2.0 (multiplier) -> Raw Price = 195 * 2.0 = 390
    # Expected: MROUND(390, 100) = 400.0
    prod.profit_margin = 2.0
    db_session.commit()
    assert catalog.get_suggested_price(prod.id) == 400.0

    # 4. Test exact multiple of 100
    # Cost = 100, Labor = 0.0, Merma = 0.0, Margin = 1.0 -> Raw Price = 100
    # Expected: 100.0
    prod.labor_cost = 0.0
    prod.waste_rate = 0.0
    prod.profit_margin = 1.0
    db_session.commit()
    assert catalog.get_suggested_price(prod.id) == 100.0

    # 5. Test Round DOWN (Excel behavior)
    # Raw Price = 149 -> 100
    # Cost = 149, Extras=0, Margin=1.0
    ing.cost = 149.0
    db_session.commit()
    assert catalog.get_suggested_price(prod.id) == 100.0

    # 6. Test Round UP (Half away from zero - Excel behavior)
    # Raw Price = 150 -> 200
    ing.cost = 150.0
    db_session.commit()
    assert catalog.get_suggested_price(prod.id) == 200.0
