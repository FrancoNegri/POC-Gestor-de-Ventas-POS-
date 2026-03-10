from src.models import Ingredient, Product, Recipe
from src.services.catalog_service import CatalogService

def seed_mock_data(session):
    """
    Populates the session with a realistic number of products and ingredients 
    for performance testing, without reading large CSV files.
    """
    catalog = CatalogService(session)
    
    # 1. Create 50 base ingredients
    ingredients = []
    for i in range(50):
        ing = Ingredient(name=f"Ing_{i}", unit="kg", cost=10.0 + i)
        session.add(ing)
        ingredients.append(ing)
    session.commit()
    
    # 2. Create 30 intermediate sub-recipes (each uses 2-3 ingredients)
    sub_recipes = []
    for i in range(30):
        p = Product(name=f"SubRecipe_{i}", is_intermediate=True, yield_amount=1.0)
        session.add(p)
        session.flush()
        sub_recipes.append(p)
        
        # Add 3 ingredients to each sub-recipe
        for j in range(3):
            ing = ingredients[(i + j) % 50]
            catalog.add_recipe_item(p.id, ingredient_id=ing.id, quantity=0.1)
    
    # 3. Create 50 final products (each uses 1-2 sub-recipes and 2-3 ingredients)
    for i in range(50):
        p = Product(name=f"FinalProduct_{i}", yield_amount=1.0, profit_margin=1.0)
        session.add(p)
        session.flush()
        
        # Add 2 sub-recipes
        for j in range(2):
            sub = sub_recipes[(i + j) % 30]
            catalog.add_recipe_item(p.id, sub_product_id=sub.id, quantity=1.0)
            
        # Add 2 ingredients
        for j in range(2):
            ing = ingredients[(i + j + 5) % 50]
            catalog.add_recipe_item(p.id, ingredient_id=ing.id, quantity=0.05)
            
    session.commit()
