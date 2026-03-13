import os
import sys
import pandas as pd
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# Add src to path
sys.path.append(os.getcwd())

from src.models import Product, Base

def validate_sorting():
    db_path = "sales_manager.db"
    if not os.path.exists(db_path):
        print(f"❌ Error: {db_path} no encontrado.")
        sys.exit(1)

    engine = create_engine(f"sqlite:///{db_path}")
    Session = sessionmaker(bind=engine)
    session = Session()

    # 1. Read expected order from ganancia.csv
    csv_path = os.path.join("seeds", "ganancia.csv")
    with open(csv_path, "r", encoding="utf-8", errors="replace") as f:
        lines = f.readlines()

    expected_order = []
    for line in lines[1:]:
        parts = line.split("\t")
        if len(parts) < 6: continue
        name = parts[0].strip()
        margin_str = parts[5].strip()
        if name and margin_str:
            expected_order.append(name.lower())

    # 2. Read actual order from DB (Active Salable Products)
    # This matches CatalogService.get_active_salable_products
    actual_products = session.query(Product).filter_by(is_active=True, is_intermediate=False).order_by(Product.display_order, Product.name).all()
    actual_order = [p.name.lower() for p in actual_products]

    # 3. Compare
    print(f"🔍 Validando orden de {len(expected_order)} productos...")
    
    errors = []
    # We only check if the products present in ganancia.csv appear in the same relative order in the DB
    # Filter actual_order to only include products that are in expected_order
    actual_filtered = [name for name in actual_order if name in expected_order]
    
    # Also filter expected_order to only include products that are in the DB (active and salable)
    expected_filtered = [name for name in expected_order if name in actual_order]

    if len(actual_filtered) != len(expected_filtered):
        print(f"⚠️  Advertencia: Desajuste en cantidad de productos encontrados.")
        print(f"CSV (en DB): {len(expected_filtered)}")
        print(f"DB (en CSV): {len(actual_filtered)}")

    for i in range(min(len(actual_filtered), len(expected_filtered))):
        if actual_filtered[i] != expected_filtered[i]:
            errors.append(f"Posición {i+1}: Se esperaba '{expected_filtered[i]}', se encontró '{actual_filtered[i]}'")

    if errors:
        print("❌ ERROR DE ORDEN DETECTADO:")
        for err in errors[:10]: # Show first 10
            print(f"  - {err}")
        if len(errors) > 10:
            print(f"  ... y {len(errors)-10} errores más.")
        sys.exit(1)
    else:
        print("✅ El orden de los productos en la DB coincide con ganancia.csv")
        sys.exit(0)

if __name__ == "__main__":
    validate_sorting()
