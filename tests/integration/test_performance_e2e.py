import pytest
import time
from src.services.catalog_service import CatalogService

def test_pos_grid_rendering_performance(db_session_with_data):
    """
    Integration Test: Measures cost calculation for ALL products.
    Simulates the overhead of rendering the Product Grid UI.
    Requires db_session_with_data (seeded with ~100+ recipes).
    """
    service = CatalogService(db_session_with_data)
    
    # 1. Fetch all products (final and intermediate)
    all_prods = service.get_all_active_products()
    count = len(all_prods)
    print(f"\nSeeded products count: {count}")
    
    # 2. Measure cumulative time to calculate cost for EVERY product
    start_time = time.perf_counter()
    for p in all_prods:
        _ = service.get_product_cost(p.id)
    end_time = time.perf_counter()
    
    duration_ms = (end_time - start_time) * 1000
    avg_per_prod = duration_ms / count if count > 0 else 0
    
    print(f"\nTotal time for {count} products: {duration_ms:.4f} ms")
    print(f"Average time per product: {avg_per_prod:.4f} ms")
    
    # Target: To avoid the reported 1-2 second lag, 
    # the total calculation for all products should be well under 200ms.
    assert duration_ms < 500 # Threshold to ensure it's not the bottleneck
