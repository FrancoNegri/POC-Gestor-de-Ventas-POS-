import os
import sys

# Asegurar que el script vea la carpeta src
sys.path.append(os.getcwd())

from src.models import init_db, Session, Ingredient, Product, Recipe, Config, Base, engine
from src.services.inventory_service import InventoryService

def clean_value(val):
    if not val or val.strip() == "" or val.strip() == "#DIV/0!":
        return 0.0
    return float(val.replace(".", "").replace(",", ".").strip())

def seed():
    init_db()
    session = Session()
    service = InventoryService(session)
    
    # Limpiar tablas para un inicio fresco
    Base.metadata.drop_all(engine)
    Base.metadata.create_all(engine)
    
    current_category = ""
    current_location = ""
    
    csv_path = os.path.join("seeds", "costos.csv")
    if not os.path.exists(csv_path):
        print(f"Error: No se encuentra {csv_path}")
        return

    with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    for line in lines:
        parts = line.strip().split("\t")
        if not parts or parts[0].strip() == "": continue
        
        # Detectar cabeceras de sección
        if "precio" in line.lower() and "unidad" in line.lower():
            header = parts[0].strip()
            if "Otros/sub-recetas" in header:
                current_category = "Sub-Recetas"
                current_location = "Interno"
            else:
                current_location = header
                # Intentar deducir categoría
                if "fruta" in header.lower(): current_category = "Frutas"
                elif "verdura" in header.lower(): current_category = "Verduras"
                elif "papelera" in header.lower(): current_category = "Packaging"
                elif "queseria" in header.lower(): current_category = "Lácteos"
                else: current_category = "Materia Prima"
            continue

        name = parts[0].strip()
        
        # Manejar Sub-Recetas como Productos E Ingredientes (híbrido)
        if current_category == "Sub-Recetas":
            cost_idx = 3 if len(parts) > 3 else 1
            cost = clean_value(parts[cost_idx])
            if cost > 0:
                # 1. Crear como Producto Intermedio (para el POS y para seed_recipes)
                p = Product(
                    name=name, 
                    is_intermediate=True, 
                    profit_margin=0.0, 
                    labor_cost=0.0, 
                    yield_amount=1.0, 
                    yield_unit="kg"
                )
                session.add(p)
                
                # 2. Crear también como Ingrediente (para que seed_recipes lo encuentre al linkear)
                # Esto es necesario para sub-recetas que no tienen su propio desglose en precio_recetas.csv
                service.create_ingredient(
                    name=name,
                    unit="kg",
                    total_price=cost,
                    total_qty=1.0,
                    category="Sub-Recetas",
                    location="Interno"
                )
            continue

        # Manejar Ingredientes
        price = clean_value(parts[1]) if len(parts) > 1 else 0.0
        unit_qty = clean_value(parts[2]) if len(parts) > 2 else 1.0
        
        if unit_qty == 0: unit_qty = 1.0
        
        # Deducir unidad de medida del nombre o contexto
        unit_name = "unid."
        lname = name.lower()
        if " kg" in lname or "kgr" in lname or "5lt" in lname: unit_name = "kg/lt"
        elif "gr" in lname or "ml" in lname: unit_name = "gr/ml"
        
        try:
            service.create_ingredient(
                name=name,
                unit=unit_name,
                total_price=price if price > 0 else clean_value(parts[3]) if len(parts)>3 else 0,
                total_qty=unit_qty if price > 0 else 1.0,
                category=current_category,
                location=current_location
            )
            # print(f"Cargado: {name}")
        except Exception as e:
            print(f"Error cargando {name}: {e}")
            session.rollback()

    session.commit()
    print("¡Base de Datos populada con éxito desde costos.csv!")

if __name__ == "__main__":
    seed()
