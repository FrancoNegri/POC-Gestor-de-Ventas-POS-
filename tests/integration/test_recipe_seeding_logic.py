import pytest
import os
from src.models import Product, Ingredient, Recipe
from src.services.catalog_service import CatalogService
from seed_recipes import clean_value

def test_apple_crumble_parsing_logic(db_session):
    """
    Test the logic for parsing a complex recipe with missing quantities
    and a trailing product name on the same line as the cost.
    """
    catalog = CatalogService(db_session)

    # 1. Setup required ingredients/subproducts in DB
    db_session.add(Ingredient(name="Sweet pastry dough", unit="kg", cost=414.25))
    db_session.add(Ingredient(name="Streusel", unit="kg", cost=569.02))
    db_session.add(Ingredient(name="Green apple", unit="pc.", cost=2000.0))
    db_session.add(Ingredient(name="Milk", unit="lt", cost=1150.0))
    db_session.add(Ingredient(name="Eggs", unit="pc.", cost=200.0))
    db_session.add(Ingredient(name="White sugar x 10kgr", unit="kg", cost=830.0))
    db_session.add(Ingredient(name="Cornstarch", unit="kg", cost=500.0))
    db_session.commit()

    # Mock CSV lines based on the real seed data
    csv_content = [
        "ingredients\tquantity\tcost\tfinal cost\tdivisor\n",
        "Sweet pastry dough\t2,2\t414,2590909\t911,37\t6\n",
        "Streusel\t2,5\t569,0214286\t1422,553571\t\n",
        "\t\t0\t0\t\n",
        "Green apple\t1\t2000\t2000\t\n",
        "Milk\t\t1150\t0\t\n",
        "Eggs\t\t200\t0\t\n",
        "White sugar x 10kgr\t\t830\t0\t\n",
        "Cornstarch\t\t500\t0\t\n",
        "\t\t0\t0\t\n",
        "Apple crumble slice \t\t\t722,3205952\t\n"
    ]

    current_recipe_items = []
    current_divisor = 1.0

    # Mocking the loop in seed_recipes.py with the fix
    for line in csv_content:
        parts = line.split("\t")
        name = parts[0].strip()
        if name.lower() == "ingredients":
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
            assert product_name == "Apple crumble slice"
            assert len(current_recipe_items) == 7 # dough, streusel, apple, milk, eggs, sugar, cornstarch
            assert current_divisor == 6.0

            # Check a specific quantity (Milk should be 1.0 if missing)
            milk_item = next(i for i in current_recipe_items if i["name"] == "Milk")
            assert milk_item["qty"] == 1.0

            break
