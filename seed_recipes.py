import os
import sys

# Asegurar que el script vea la carpeta src
sys.path.append(os.getcwd())

from src.models import init_db, Session, Ingredient, Product, Recipe
from src.services.catalog_service import CatalogService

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
            
        # Si no tiene cantidad (parts[1]), es el nombre del producto final que cierra la receta
        qty_str = parts[1].strip() if len(parts) > 1 else ""
        
        if qty_str != "" and qty_str != "0":
            # Es un ingrediente o sub-producto de la receta actual
            qty = clean_value(qty_str)
            divisor_val = clean_value(parts[4]) if len(parts) > 4 else 0
            if divisor_val > 0: current_divisor = divisor_val
            
            # Buscar si es ingrediente o producto
            ing = session.query(Ingredient).filter_by(name=name).first()
            prod = session.query(Product).filter_by(name=name).first()
            
            if ing:
                current_recipe_items.append({"type": "ing", "id": ing.id, "qty": qty})
            elif prod:
                current_recipe_items.append({"type": "prod", "id": prod.id, "qty": qty})
        elif qty_str == "" and name != "" and len(current_recipe_items) > 0:
            # Es el producto final
            product_name = name
            p = session.query(Product).filter_by(name=product_name).first()
            # Determine yield unit (heuristic: if name contains "masa", "pure" or is usually by weight, use kg)
            yield_unit = "unid."
            lname = product_name.lower()
            if "masa" in lname or "pure" in lname or "crema" in lname or "ganache" in lname or "arenado" in lname:
                yield_unit = "kg"

            if not p:
                # Create product if not exists
                p = Product(name=product_name, is_intermediate=False, yield_amount=current_divisor, yield_unit=yield_unit, profit_margin=1.0)
                session.add(p)
                session.flush()
            else:
                # Update divisor and unit
                p.yield_amount = current_divisor
                p.yield_unit = yield_unit

            
            # Guardar items de receta
            session.query(Recipe).filter_by(product_id=p.id).delete()
            
            for item in current_recipe_items:
                if item["type"] == "ing":
                    catalog_service.add_recipe_item(p.id, item["qty"], ingredient_id=item["id"])
                else:
                    catalog_service.add_recipe_item(p.id, item["qty"], sub_product_id=item["id"])
            
            print(f"Receta cargada: {product_name} (Rendimiento: {current_divisor})")
            
            # Reset para la siguiente receta
            current_recipe_items = []
            current_divisor = 1.0

    session.commit()
    print("¡Recetas populadas con éxito desde precio_recetas.csv!")

if __name__ == "__main__":
    seed_recipes()
