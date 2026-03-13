import os
import sys
from sqlalchemy import func

# Ensure src is visible
sys.path.append(os.getcwd())

from src.models import init_db, Session, Ingredient, Product, Recipe, Base, engine
from src.services.inventory_service import InventoryService
from src.services.catalog_service import CatalogService

def clean_value(val):
    if not val or val.strip() == "" or val.strip() == "#DIV/0!" or val.strip() == "#N/A":
        return 0.0
    # Handle European/LatAm format: 1.234,56 -> 1234.56
    val = val.strip().replace(".", "").replace(",", ".")
    try:
        return float(val)
    except ValueError:
        return 0.0

def seed():
    print("🚀 Starting fresh seed...")
    init_db()
    session = Session()
    inv_service = InventoryService(session)
    cat_service = CatalogService(session)
    
    # 1. Clear everything
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    # --- PHASE 1: LOAD INGREDIENTS AND SUB-RECETAS FROM costos.csv ---
    csv_path_costos = os.path.join("seeds", "costos.csv")
    if not os.path.exists(csv_path_costos):
        print(f"❌ Error: {csv_path_costos} not found")
        return

    print("📄 Processing costos.csv...")
    current_category = "General"
    current_location = "Principal"
    
    with open(csv_path_costos, "r", encoding="utf-8", errors="replace") as f:
        for line in f:
            parts = line.strip().split("\t")
            if not parts or not parts[0].strip(): continue
            
            # Header detection
            if "precio" in line.lower() and "unidad" in line.lower():
                header = parts[0].strip()
                if "Otros/sub-recetas" in header:
                    current_category = "Sub-Recetas"
                    current_location = "Interno"
                else:
                    current_location = header
                    if "fruta" in header.lower(): current_category = "Frutas"
                    elif "verdura" in header.lower(): current_category = "Verduras"
                    elif "papelera" in header.lower(): current_category = "Packaging"
                    elif "queseria" in header.lower(): current_category = "Lácteos"
                    else: current_category = "Materia Prima"
                continue

            name = parts[0].strip()
            
            if current_category == "Sub-Recetas":
                # Create as Product (is_intermediate=True)
                # We do NOT create it as an ingredient.
                cost_val = clean_value(parts[3]) if len(parts) > 3 else clean_value(parts[1])
                p = Product(
                    name=name,
                    is_intermediate=True,
                    yield_amount=1.0,
                    yield_unit="kg",
                    profit_margin=1.0,
                    labor_cost=0.0,
                    waste_rate=0.0
                )
                session.add(p)
            else:
                # Create as Ingredient
                price = clean_value(parts[1]) if len(parts) > 1 else 0.0
                unit_qty = clean_value(parts[2]) if len(parts) > 2 else 1.0
                if unit_qty == 0: unit_qty = 1.0
                
                # Unit deduction
                unit_name = "unid."
                lname = name.lower()
                if " kg" in lname or "kgr" in lname or "5lt" in lname: unit_name = "kg/lt"
                elif "gr" in lname or "ml" in lname: unit_name = "gr/ml"
                
                try:
                    inv_service.create_ingredient(
                        name=name,
                        unit=unit_name,
                        total_price=price if price > 0 else (clean_value(parts[3]) if len(parts)>3 else 0),
                        total_qty=unit_qty
                    )
                except Exception as e:
                    # Ignore duplicates or errors for now if they happen in source
                    pass
    
    session.commit()

    # --- PHASE 2: LOAD RECIPES FROM precio_recetas.csv ---
    csv_path_recetas = os.path.join("seeds", "precio_recetas.csv")
    print("📄 Processing precio_recetas.csv...")
    
    with open(csv_path_recetas, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    current_items = []
    current_yield = 1.0
    
    for i, line in enumerate(lines):
        parts = [p.strip() for p in line.split("\t")]
        if not parts: continue
        
        name = parts[0]
        if name.lower() == "ingredientes":
            current_items = []
            current_yield = 1.0
            continue
            
        qty_str = parts[1] if len(parts) > 1 else ""
        cost_str = parts[2] if len(parts) > 2 else ""
        total_cost_str = parts[3] if len(parts) > 3 else ""
        divisor_str = parts[4] if len(parts) > 4 else ""

        # Case 1: Recipe Item (Ingredient or Sub-Product)
        if name and (qty_str or (cost_str and cost_str != "0")):
            qty = clean_value(qty_str)
            if qty == 0 and cost_str: qty = 1.0
            
            # Yield detection (divisor)
            div = clean_value(divisor_str)
            if div > 0: current_yield = div
            
            # Find resource
            # Priority: Ingredient, then Product
            res_ing = session.query(Ingredient).filter(func.lower(Ingredient.name) == func.lower(name)).first()
            res_prod = session.query(Product).filter(func.lower(Product.name) == func.lower(name)).first()
            
            if res_ing:
                current_items.append({"type": "ing", "id": res_ing.id, "qty": qty})
            elif res_prod:
                current_items.append({"type": "prod", "id": res_prod.id, "qty": qty})
            else:
                # If not found, maybe create as a simple ingredient with fixed cost?
                # For now, just print a warning
                # print(f"⚠️ Warning: resource '{name}' not found in costs.")
                pass

        # Case 2: Recipe Definition (Final Product or named Sub-Recipe)
        # Usually follows a block of ingredients
        elif name and not qty_str and not cost_str and total_cost_str:
            # We found a recipe name
            product_name = name
            
            # Check if it already exists as intermediate
            p = session.query(Product).filter(func.lower(Product.name) == func.lower(product_name)).first()
            
            yield_unit = "unid."
            lname = product_name.lower()
            if any(x in lname for x in ["masa", "pure", "crema", "ganache", "arenado", "pionono", "bizcochuelo"]):
                yield_unit = "kg"

            if not p:
                p = Product(
                    name=product_name, 
                    is_intermediate=False, 
                    yield_amount=current_yield, 
                    yield_unit=yield_unit, 
                    profit_margin=1.0
                )
                session.add(p)
                session.flush()
            else:
                # Update yield if it was already created as intermediate
                p.yield_amount = current_yield
                p.yield_unit = yield_unit

            # Clear and add items
            session.query(Recipe).filter_by(product_id=p.id).delete()
            for item in current_items:
                if item["type"] == "ing":
                    cat_service.add_recipe_item(p.id, item["qty"], ingredient_id=item["id"])
                else:
                    cat_service.add_recipe_item(p.id, item["qty"], sub_product_id=item["id"])
            
            current_items = []
            current_yield = 1.0

    session.commit()

    # --- PHASE 3: UPDATE PROFIT MARGINS FROM ganancia.csv ---
    csv_path_margins = os.path.join("seeds", "ganancia.csv")
    if os.path.exists(csv_path_margins):
        print("📄 Updating profit margins from ganancia.csv...")
        with open(csv_path_margins, "r", encoding="utf-8", errors="replace") as f:
            lines = f.readlines()
            for line in lines[1:]:
                parts = line.split("\t")
                if len(parts) < 6: continue
                
                name = parts[0].strip()
                labor = clean_value(parts[2]) or 0.85
                waste = clean_value(parts[3]) or 0.1
                margin = clean_value(parts[5])
                
                if margin > 0:
                    p = session.query(Product).filter(func.lower(Product.name) == func.lower(name)).first()
                    if p:
                        p.profit_margin = margin
                        p.labor_cost = labor
                        p.waste_rate = waste
        session.commit()

    print("✅ Seed completed successfully!")

if __name__ == "__main__":
    seed()
