import os
import sys
from sqlalchemy import func

# Ensure src is visible
sys.path.append(os.getcwd())

from src.models import Session, Product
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

def validate_prices():
    session = Session()
    service = CatalogService(session)
    
    csv_path = os.path.join("seeds", "ganancia.csv")
    if not os.path.exists(csv_path):
        print(f"❌ Error: {csv_path} not found")
        return

    print("\n🔍 Comparación de Precios: ganancia.csv vs. CatalogService")
    print("=" * 100)
    print(f"{'PRODUCTO':<40} | {'PRECIO CSV':<12} | {'PRECIO SERV':<12} | {'ESTADO'}")
    print("-" * 100)

    with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()
        
    matches = 0
    errors = 0
    not_found = 0

    # Local cache to speed up recursive cost calculations
    shared_cache = {}

    for line in lines[1:]: # Skip header
        parts = line.split("\t")
        if len(parts) < 7: continue
        
        name = parts[0].strip()
        if not name: continue
        
        csv_price = clean_value(parts[6])
        if csv_price <= 0: continue
        
        # Find product in DB (case-insensitive)
        product = session.query(Product).filter(func.lower(Product.name) == func.lower(name)).first()
        
        if not product:
            print(f"{name[:40]:<40} | {csv_price:<12.2f} | {'NO ENCONTRADO':<12} | ⚠️")
            not_found += 1
            continue
            
        # Calculate suggested price using the same service the UI uses
        service_price = service.get_suggested_price(product.id, _cache=shared_cache)
        diff = abs(service_price - csv_price)
        
        if diff < 1.0: # Tolerance for float precision
            status = "✅ OK"
            matches += 1
        else:
            status = f"❌ DIFF: {service_price - csv_price:+.2f}"
            errors += 1
            
        print(f"{name[:40]:<40} | {csv_price:<12.2f} | {service_price:<12.2f} | {status}")

    print("=" * 100)
    print(f"RESUMEN: {matches} Correctos | {errors} Discrepancias | {not_found} No encontrados en DB")
    print("=" * 100)
    
    if errors > 0:
        print(f"❌ ERROR: Se detectaron {errors} discrepancias en los precios.")
        sys.exit(1)
    else:
        print("✅ Validación de precios completada con éxito.")
        sys.exit(0)

if __name__ == "__main__":
    validate_prices()
