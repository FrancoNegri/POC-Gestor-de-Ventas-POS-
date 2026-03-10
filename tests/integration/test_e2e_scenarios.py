import pytest
from src.models import Ingredient, Product, Recipe, Order, Sale, Config
from src.services.catalog_service import CatalogService
from src.services.sales_service import SalesService
from src.services.inventory_service import InventoryService

def test_e2e_production_and_nesting(db_session):
    """
    E2E - UC1 & UC2: Recetas anidadas, rendimientos y precios dinámicos.
    """
    catalog = CatalogService(db_session)
    
    # 1. Materia Prima
    harina = Ingredient(name="Harina", unit="kg", cost=100) # $100/kg
    manteca = Ingredient(name="Manteca", unit="kg", cost=1000) # $1000/kg
    db_session.add_all([harina, manteca])
    db_session.commit()
    
    # 2. Sub-receta: Masa (Rinde 5kg)
    masa = Product(name="Masa Master", yield_amount=5.0, labor_cost=0.0, waste_rate=0.0, profit_margin=1.0, is_intermediate=True)
    db_session.add(masa)
    db_session.flush()
    # Receta: 4kg harina + 1kg manteca = $400 + $1000 = $1400 total.
    # Costo unitario (por kg) = 1400 / 5 = $280.
    catalog.add_recipe_item(masa.id, ingredient_id=harina.id, quantity=4.0)
    catalog.add_recipe_item(masa.id, ingredient_id=manteca.id, quantity=1.0)
    
    # 3. Producto Final: Galletita (Rinde 1 unidad, usa 0.1kg de masa, Margen 2.0x)
    galleta = Product(name="Galleta de Manteca", yield_amount=1.0, profit_margin=2.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add(galleta)
    db_session.flush()
    # Costo = 0.1kg * $280 = $28.
    catalog.add_recipe_item(galleta.id, sub_product_id=masa.id, quantity=0.1)
    
    db_session.commit()
    
    # Validaciones
    assert catalog.get_product_cost(masa.id) == 280.0
    assert catalog.get_product_cost(galleta.id) == 28.0
    # 28 * 2.0 = 56 -> MROUND(56, 100) = 100
    assert catalog.get_suggested_price(galleta.id) == 100.0

def test_e2e_pos_discount_and_snapshotting(db_session):
    """
    E2E - UC3 & UC4: Flujo POS, Descuento Efectivo e Inmutabilidad.
    """
    catalog = CatalogService(db_session)
    sales = SalesService(db_session)
    
    # Setup
    db_session.add(Config(key="cash_discount", value=0.10))
    ing = Ingredient(name="Insumo", unit="un", cost=100)
    prod = Product(name="Producto Test", yield_amount=1, profit_margin=2.0, labor_cost=0.0, waste_rate=0.0) # Precio $200
    db_session.add_all([ing, prod])
    db_session.flush()
    catalog.add_recipe_item(prod.id, ingredient_id=ing.id, quantity=1)
    db_session.commit()
    
    # Venta
    sales.add_to_order(table_number=10, product_id=prod.id, quantity=1)
    sale_id = sales.close_sale(table_number=10, payment_method="Efectivo")
    
    # Validar Descuento: 200 - 10% = 180
    sale = db_session.get(Sale, sale_id)
    assert sale.total_amount == 180.0
    
    # Cambiar realidad (Inflación)
    ing.cost = 500.0 # Costo sube de 100 a 500
    prod.profit_margin = 3.0 # Margen sube de 2.0x a 3.0x
    db_session.commit()
    
    # El precio nuevo sería: (500) * 3 = $1500.
    # Pero la venta cerrada DEBE mantener $180 (precio) y $100 (costo).
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    assert order.snapshot_unit_price == 180.0
    assert order.snapshot_unit_cost == 100.0
    
    # El catálogo sí refleja el nuevo costo
    assert catalog.get_product_cost(prod.id) == 500.0

from src.services.exceptions import CircularDependencyError

def test_e2e_circular_dependency_rejection(db_session):
    """
    E2E - UC5: Prevención de dependencias circulares.
    """
    catalog = CatalogService(db_session)
    p1 = Product(name="A")
    p2 = Product(name="B")
    db_session.add_all([p1, p2])
    db_session.commit()

    # A depende de B
    catalog.add_recipe_item(p1.id, sub_product_id=p2.id, quantity=1)

    # Intentar que B dependa de A debe fallar
    with pytest.raises(CircularDependencyError) as exc:
        catalog.add_recipe_item(p2.id, sub_product_id=p1.id, quantity=1)

    assert "Cycle detected" in str(exc.value)

def test_e2e_total_sales_volume(db_session):
    """
    E2E - UC6: Verificar que el monto total vendido se acumule correctamente 
    a través de múltiples transacciones.
    """
    catalog = CatalogService(db_session)
    sales = SalesService(db_session)
    
    # 1. Configurar productos con precios fijos (Margen 1.0x para simplificar)
    # Producto A: Costo 100, Margen 1.0 -> Precio 100
    ing_a = Ingredient(name="Insumo A", unit="un", cost=100)
    prod_a = Product(name="Producto A", yield_amount=1, profit_margin=1.0, labor_cost=0.0, waste_rate=0.0)
    
    # Producto B: Costo 50, Margen 2.0x -> Precio 100
    ing_b = Ingredient(name="Insumo B", unit="un", cost=50)
    prod_b = Product(name="Producto B", yield_amount=1, profit_margin=2.0, labor_cost=0.0, waste_rate=0.0)
    
    db_session.add_all([ing_a, ing_b, prod_a, prod_b])
    db_session.flush()
    catalog.add_recipe_item(prod_a.id, ingredient_id=ing_a.id, quantity=1)
    catalog.add_recipe_item(prod_b.id, ingredient_id=ing_b.id, quantity=1)
    db_session.commit()

    # 2. Transacción 1: 2 unidades de Producto A (Total: 200)
    # Usamos Tarjeta para evitar descuentos automáticos de efectivo y validar el monto base
    sales.add_to_order(table_number=1, product_id=prod_a.id, quantity=2)
    sale_id_1 = sales.close_sale(table_number=1, payment_method="Tarjeta")
    
    # 3. Transacción 2: 3 unidades de Producto B (Total: 300)
    sales.add_to_order(table_number=2, product_id=prod_b.id, quantity=3)
    sale_id_2 = sales.close_sale(table_number=2, payment_method="Tarjeta")

    # 4. Verificación de montos individuales
    sale_1 = db_session.get(Sale, sale_id_1)
    sale_2 = db_session.get(Sale, sale_id_2)
    
    assert sale_1.total_amount == 200.0
    assert sale_2.total_amount == 300.0

    # 5. Verificación del Volumen Total Vendido en el sistema
    total_recaudado = db_session.query(Sale.total_amount).all()
    suma_total = sum(amount[0] for amount in total_recaudado)
    
    assert suma_total == 500.0
