# Technical Design Document: Performance Optimization for Recipe Calculations

## Goal
Reduce the latency when viewing recipe details and browsing the product catalog. The target is to reduce the execution time of cost calculations from 1-2 seconds to under 100ms for complex trees.

## Problem Statement
The current implementation of `CatalogService.get_product_cost` and `CatalogService.get_recipe_breakdown` performs redundant recursive calculations. In a nested recipe structure, common sub-recipes are recalculated every time they appear in any branch of the tree.

## Proposed Solution: Memoization
Introduce a memoization pattern in `CatalogService`. 

1. **Short-lived Request Cache:** Use a dictionary to store the results of `get_product_cost(product_id)` during a single high-level call (like rendering a grid or a dialog).
2. **Implementation Details:**
   - Add a `_cost_cache = {}` to the `CatalogService` or pass a cache dictionary through the recursive calls.
   - Before calculating the cost of a `product_id`, check if it's in the cache.
   - If found, return the cached value.
   - If not found, calculate, store in cache, and return.

## Testing Strategy
1. **Unit Tests:** 
   - Measure execution time for a synthetic deep tree (depth 20).
   - Verify that repeated calls to the same tree use the cache.
2. **Integration Tests:**
   - Measure time for `get_recipe_breakdown` with the actual seeded database (100+ recipes).
   - Ensure the "Product Grid" rendering logic (which calls cost for many products) is performant.

## Tablet Optimization
Faster responses improve the "snappiness" of the touch interface, preventing user frustration during rapid navigation.
