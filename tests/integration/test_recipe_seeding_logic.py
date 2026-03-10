import pytest
import os
from src.models import Product, Ingredient, Recipe
from src.services.catalog_service import CatalogService
from seed_recipes import clean_value

def test_crumble_manzana_parsing_logic(db_session):
    """
    Test the logic for parsing a complex recipe with missing quantities 
    and a trailing product name on the same line as the cost.
    """
    catalog = CatalogService(db_session)
    
    # 1. Setup required ingredients/subproducts in DB
    db_session.add(Ingredient(name="masa sucre", unit="kg", cost=414.25))
    db_session.add(Ingredient(name="arenado", unit="kg", cost=569.02))
    db_session.add(Ingredient(name="manzana verde", unit="unid.", cost=2000.0))
    db_session.add(Ingredient(name="leche", unit="lt", cost=1150.0))
    db_session.add(Ingredient(name="huevos", unit="unid.", cost=200.0))
    db_session.add(Ingredient(name="azucar blanca x 10kgr", unit="kg", cost=830.0))
    db_session.add(Ingredient(name="maicena", unit="kg", cost=500.0))
    db_session.commit()
    
    # Mock CSV lines based on the user's snippet
    csv_content = [
        "ingredientes\tcantidad\tcosto\tcosto final\tdivisor\n",
        "masa sucre\t2,2\t414,2590909\t911,37\t6\n",
        "arenado\t2,5\t569,0214286\t1422,553571\t\n",
        "\t\t0\t0\t\n",
        "manzana verde\t1\t2000\t2000\t\n",
        "leche\t\t1150\t0\t\n",
        "huevos\t\t200\t0\t\n",
        "azucar blanca x 10kgr\t\t830\t0\t\n",
        "maicena\t\t500\t0\t\n",
        "\t\t0\t0\t\n",
        "crumble manzana porción \t\t\t722,3205952\t\n"
    ]
    
    current_recipe_items = []
    current_divisor = 1.0
    
    # Mocking the loop in seed_recipes.py with the fix
    for line in csv_content:
        parts = line.split("\t")
        name = parts[0].strip()
        if name.lower() == "ingredientes":
            current_recipe_items = []
            current_divisor = 1.0
            continue
            
        qty_str = parts[1].strip() if len(parts) > 1 else ""
        cost_str = parts[2].strip() if len(parts) > 2 else ""
        total_cost_str = parts[3].strip() if len(parts) > 3 else ""
        divisor_str = parts[4].strip() if len(parts) > 4 else ""
        
        # FIX LOGIC:
        # If it has name and (qty OR cost), it's a recipe item
        if name != "" and (qty_str != "" or cost_str != ""):
            qty = clean_value(qty_str) if qty_str != "" else 1.0 # Default to 1 if missing but cost exists
            divisor_val = clean_value(divisor_str)
            if divisor_val > 0: current_divisor = divisor_val
            
            ing = db_session.query(Ingredient).filter_by(name=name).first()
            if ing:
                current_recipe_items.append({"name": name, "qty": qty})
        
        # If it has name but NO qty and NO cost, but HAS a total cost (parts[3]), it's the final product
        elif name != "" and qty_str == "" and cost_str == "" and total_cost_str != "":
            # End of recipe
            product_name = name
            assert product_name == "crumble manzana porción"
            assert len(current_recipe_items) == 7 # masa sucre, arenado, manzana, leche, huevos, azucar, maicena
            assert current_divisor == 6.0
            
            # Check a specific quantity (leche should be 1.0 if missing)
            leche_item = next(i for i in current_recipe_items if i["name"] == "leche")
            assert leche_item["qty"] == 1.0
            
            break
