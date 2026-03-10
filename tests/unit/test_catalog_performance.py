import pytest
import time
from src.models import Product, Ingredient, Recipe
from src.services.catalog_service import CatalogService

def test_catalog_cost_calculation_performance(db_session):
    """
    Performance Unit Test: Measures time to calculate a deep tree.
    """
    service = CatalogService(db_session)
    
    # 1. Create a base ingredient
    ing = Ingredient(name="Base Ing", unit="kg", cost=100)
    db_session.add(ing)
    db_session.commit()
    
    # 2. Create a deep tree of sub-products (depth 10)
    # P1 -> P2 -> P3 -> ... -> P10 -> Ingredient
    prev_id = None
    for i in range(10, 0, -1):
        p = Product(name=f"SubP_{i}", is_intermediate=True, yield_amount=1.0)
        db_session.add(p)
        db_session.flush()
        
        if i == 10:
            # Bottom level uses ingredient
            db_session.add(Recipe(product_id=p.id, ingredient_id=ing.id, quantity=1.0))
        else:
            # Other levels use the previous product
            db_session.add(Recipe(product_id=p.id, sub_product_id=prev_id, quantity=1.0))
        
        prev_id = p.id
        db_session.commit()

    # 3. Create a final product that uses the top of the tree 5 times (redundant paths)
    final_p = Product(name="Final Product Performance", yield_amount=1.0)
    db_session.add(final_p)
    db_session.flush()
    for _ in range(5):
        db_session.add(Recipe(product_id=final_p.id, sub_product_id=prev_id, quantity=1.0))
    db_session.commit()

    # 4. Measure execution time
    start_time = time.perf_counter()
    cost = service.get_product_cost(final_p.id)
    end_time = time.perf_counter()
    
    duration_ms = (end_time - start_time) * 1000
    print(f"\nExecution time for depth 10 tree with 5 redundant paths: {duration_ms:.4f} ms")
    
    assert cost == 500.0 # 5 * 100
    
    # Baseline: Current implementation might take > 1-2 ms for this small tree, 
    # but the goal is to see it drastically drop with memoization.
    # For now, let's just assert it's reasonable.
    assert duration_ms < 500 # A very conservative initial threshold
