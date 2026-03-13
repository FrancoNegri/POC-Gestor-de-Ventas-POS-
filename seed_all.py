import os
import sys
from sqlalchemy import func

# Ensure src is visible
sys.path.append(os.getcwd())

from src.models import init_db, Session, Ingredient, Product, Recipe, Base, engine
from src.services.inventory_service import InventoryService
from src.services.catalog_service import CatalogService
from seed_recipes import process_recipe_file, update_profit_margins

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
                    pass
    
    session.commit()

    # --- PHASE 2: LOAD RECIPES FROM precio_recetas.csv ---
    print("📄 Processing precio_recetas.csv...")
    process_recipe_file(session, cat_service)

    # --- PHASE 3: UPDATE PROFIT MARGINS FROM ganancia.csv ---
    print("📄 Updating profit margins and display order from ganancia.csv...")
    update_profit_margins(session)

    print("✅ Seed completed successfully!")

if __name__ == "__main__":
    seed()
