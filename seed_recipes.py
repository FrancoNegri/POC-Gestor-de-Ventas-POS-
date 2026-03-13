import os
import sys

# Asegurar que el script vea la carpeta src
sys.path.append(os.getcwd())

from src.models import init_db, Session, Ingredient, Product, Recipe
from src.services.catalog_service import CatalogService
from sqlalchemy import func

def clean_value(val):
    if not val or val.strip() == "" or val.strip() == "#N/A" or val.strip() == "#DIV/0!":
        return 0.0
    try:
        return float(val.replace(".", "").replace(",", ".").strip())
    except ValueError:
        return 0.0

def seed_recipes():
    session = Session()
    catalog_service = CatalogService(session)
    
    csv_path = os.path.join("seeds", "precio_recetas.csv")
    if not os.path.exists(csv_path):
        print(f"Error: No se encuentra {csv_path}")
        return

    with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    current_recipe_items = []
    current_divisor = 1.0
    
    for line in lines:
        parts = line.split("\t")
        if not parts: continue
        
        name = parts[0].strip()
        if name.lower() == "ingredientes":
            current_recipe_items = []
            current_divisor = 1.0
            continue
            
        qty_str = parts[1].strip() if len(parts) > 1 else ""
        cost_str = parts[2].strip() if len(parts) > 2 else ""
        total_cost_str = parts[3].strip() if len(parts) > 3 else ""
        divisor_str = parts[4].strip() if len(parts) > 4 else ""
        
        # Determine if it's a recipe item or a final product
        # 1. Recipe Item: Has name AND (qty OR individual cost)
        if name != "" and (qty_str != "" or (cost_str != "" and cost_str != "0")):
            # It's an ingredient or sub-recipe
            qty = clean_value(qty_str)
            if qty == 0 and cost_str != "": 
                qty = 1.0 # Default to 1 if qty is missing but cost is present (e.g. leche, huevos)
            
            divisor_val = clean_value(divisor_str)
            if divisor_val > 0: 
                current_divisor = divisor_val
            
            # Search for the resource (Case-insensitive)
            # Prioritize Product ONLY if it has a recipe, otherwise prefer Ingredient
            # (Solves the "Masa Madre" issue where it's a Product but lacks recipe items, 
            # so we use it as an Ingredient with its fixed cost).
            prod = session.query(Product).filter(func.lower(Product.name) == func.lower(name)).first()
            ing = session.query(Ingredient).filter(func.lower(Ingredient.name) == func.lower(name)).first()
            
            if prod and prod.recipe_items:
                current_recipe_items.append({"type": "prod", "id": prod.id, "qty": qty})
            elif ing:
                current_recipe_items.append({"type": "ing", "id": ing.id, "qty": qty})
            elif prod:
                # Product exists but no recipe, fallback to product ID as sub-recipe
                # This will trigger the CatalogService fallback to the ingredient cost.
                current_recipe_items.append({"type": "prod", "id": prod.id, "qty": qty})
                
        # 2. Final Product: Has name, NO qty, NO cost, but HAS total_cost
        elif name != "" and qty_str == "" and (cost_str == "" or cost_str == "0") and total_cost_str != "" and total_cost_str != "0":
            product_name = name
            p = session.query(Product).filter(func.lower(Product.name) == func.lower(product_name)).first()
            
            # Determine yield unit
            yield_unit = "unid."
            lname = product_name.lower()
            if any(x in lname for x in ["masa", "pure", "crema", "ganache", "arenado"]):
                yield_unit = "kg"

            if not p:
                p = Product(name=product_name, is_intermediate=False, yield_amount=current_divisor, yield_unit=yield_unit, profit_margin=1.0, labor_cost=0.85)
                session.add(p)
                session.flush()
            else:
                p.yield_amount = current_divisor
                p.yield_unit = yield_unit

            # Link recipe items
            session.query(Recipe).filter_by(product_id=p.id).delete()
            for item in current_recipe_items:
                if item["type"] == "ing":
                    catalog_service.add_recipe_item(p.id, item["qty"], ingredient_id=item["id"])
                else:
                    catalog_service.add_recipe_item(p.id, item["qty"], sub_product_id=item["id"])
            
            # print(f"Receta cargada: {product_name} (Rendimiento: {current_divisor})")
            
            # Reset
            current_recipe_items = []
            current_divisor = 1.0

    session.commit()
    print("¡Recetas populadas con éxito desde precio_recetas.csv!")
    
    # Actualizar márgenes de ganancia desde ganancia.csv
    update_profit_margins(session)

def update_profit_margins(session):
    csv_path = os.path.join("seeds", "ganancia.csv")
    if not os.path.exists(csv_path):
        print(f"Warning: No se encuentra {csv_path}. Los márgenes se mantendrán por defecto.")
        return

    with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    # Create a mapping of CSV data {name_lower: (margin, labor, waste, display_order)}
    margin_map = {}
    order_counter = 1
    for line in lines[1:]: # Skip header
        parts = line.split("\t")
        if len(parts) < 6: continue
        
        name = parts[0].strip()
        labor_str = parts[2].strip() if len(parts) > 2 else "0.85"
        waste_str = parts[3].strip() if len(parts) > 3 else "0.1"
        margin_str = parts[5].strip()
        
        if name and margin_str:
            try:
                margin = clean_value(margin_str)
                labor = clean_value(labor_str) if labor_str else 0.85
                waste = clean_value(waste_str) if waste_str else 0.1
                margin_map[name.lower()] = (margin, labor, waste, order_counter)
                order_counter += 1
            except:
                continue

    # Update Products in DB
    all_products = session.query(Product).all()
    matched_count = 0
    
    for p in all_products:
        p_name_lower = p.name.lower()
        if p_name_lower in margin_map:
            p.profit_margin, p.labor_cost, p.waste_rate, p.display_order = margin_map[p_name_lower]
            matched_count += 1
        else:
            # Throw warning if product not found in CSV (and it's a salable product)
            if not p.is_intermediate:
                # print(f"⚠️  WARNING: Producto '{p.name}' no encontrado en ganancia.csv. Parámetros sin actualizar.")
                pass

    session.commit()
    print(f"📈 Parámetros de ganancia, mano de obra y orden de visualización actualizados: {matched_count} productos procesados.")

def process_recipe_file(session, catalog_service):
    csv_path = os.path.join("seeds", "precio_recetas.csv")
    if not os.path.exists(csv_path):
        print(f"Error: No se encuentra {csv_path}")
        return

    with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    current_recipe_items = []
    current_divisor = 1.0
    
    for line in lines:
        parts = line.split("\t")
        if not parts: continue
        
        name = parts[0].strip()
        if name.lower() == "ingredientes":
            current_recipe_items = []
            current_divisor = 1.0
            continue
            
        qty_str = parts[1].strip() if len(parts) > 1 else ""
        cost_str = parts[2].strip() if len(parts) > 2 else ""
        total_cost_str = parts[3].strip() if len(parts) > 3 else ""
        divisor_str = parts[4].strip() if len(parts) > 4 else ""
        
        # Determine if it's a recipe item or a final product
        if name != "" and (qty_str != "" or (cost_str != "" and cost_str != "0")):
            qty = clean_value(qty_str)
            if qty == 0 and cost_str != "": 
                qty = 1.0
            
            divisor_val = clean_value(divisor_str)
            if divisor_val > 0: 
                current_divisor = divisor_val
            
            prod = session.query(Product).filter(func.lower(Product.name) == func.lower(name)).first()
            ing = session.query(Ingredient).filter(func.lower(Ingredient.name) == func.lower(name)).first()
            
            if prod and prod.recipe_items:
                current_recipe_items.append({"type": "prod", "id": prod.id, "qty": qty})
            elif ing:
                current_recipe_items.append({"type": "ing", "id": ing.id, "qty": qty})
            elif prod:
                current_recipe_items.append({"type": "prod", "id": prod.id, "qty": qty})
                
        elif name != "" and qty_str == "" and (cost_str == "" or cost_str == "0") and total_cost_str != "" and total_cost_str != "0":
            product_name = name
            p = session.query(Product).filter(func.lower(Product.name) == func.lower(product_name)).first()
            
            yield_unit = "unid."
            lname = product_name.lower()
            if any(x in lname for x in ["masa", "pure", "crema", "ganache", "arenado", "pionono", "bizcochuelo"]):
                yield_unit = "kg"

            if not p:
                p = Product(name=product_name, is_intermediate=False, yield_amount=current_divisor, yield_unit=yield_unit, profit_margin=1.0, labor_cost=0.85)
                session.add(p)
                session.flush()
            else:
                p.yield_amount = current_divisor
                p.yield_unit = yield_unit

            session.query(Recipe).filter_by(product_id=p.id).delete()
            for item in current_recipe_items:
                if item["type"] == "ing":
                    catalog_service.add_recipe_item(p.id, item["qty"], ingredient_id=item["id"])
                else:
                    catalog_service.add_recipe_item(p.id, item["qty"], sub_product_id=item["id"])
            
            current_recipe_items = []
            current_divisor = 1.0

    session.commit()

def seed_recipes():
    session = Session()
    catalog_service = CatalogService(session)
    process_recipe_file(session, catalog_service)
    print("¡Recetas populadas con éxito desde precio_recetas.csv!")
    update_profit_margins(session)
