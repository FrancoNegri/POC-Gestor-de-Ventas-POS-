import pytest
from src.models import Ingredient, Product, Recipe, Order, Sale, Config
from src.services.catalog_service import CatalogService
from src.services.sales_service import SalesService
from src.services.inventory_service import InventoryService

def test_e2e_production_and_nesting(db_session):
    """
    E2E - UC1 & UC2: Nested recipes, yields and dynamic prices.
    """
    catalog = CatalogService(db_session)
    
    # 1. Materia Prima
    flour = Ingredient(name="Flour", unit="kg", cost=100) # $100/kg
    butter = Ingredient(name="Manteca", unit="kg", cost=1000) # $1000/kg
    db_session.add_all([flour, butter])
    db_session.commit()
    
    # 2. Sub-recipe: Dough (yields 5kg)
    dough = Product(name="Master Dough", yield_amount=5.0, labor_cost=0.0, waste_rate=0.0, profit_margin=1.0, is_intermediate=True)
    db_session.add(dough)
    db_session.flush()
    # Recipe: 4kg flour + 1kg butter = $400 + $1000 = $1400 total.
    # Unit cost (per kg) = 1400 / 5 = $280.
    catalog.add_recipe_item(dough.id, ingredient_id=flour.id, quantity=4.0)
    catalog.add_recipe_item(dough.id, ingredient_id=butter.id, quantity=1.0)
    
    # 3. Final product: Cookie (yields 1 unit, uses 0.1kg of dough, margin 2.0x)
    galleta = Product(name="Galleta de Manteca", yield_amount=1.0, profit_margin=2.0, labor_cost=0.0, waste_rate=0.0)
    db_session.add(galleta)
    db_session.flush()
    # Cost = 0.1kg * $280 = $28.
    catalog.add_recipe_item(galleta.id, sub_product_id=dough.id, quantity=0.1)
    
    db_session.commit()
    
    # Validaciones
    assert catalog.get_product_cost(dough.id) == 280.0
    assert catalog.get_product_cost(galleta.id) == 28.0
    # 28 * 2.0 = 56 -> MROUND(56, 100) = 100
    assert catalog.get_suggested_price(galleta.id) == 100.0

def test_e2e_pos_discount_and_snapshotting(db_session):
    """
    E2E - UC3 & UC4: POS flow, cash discount and immutability.
    """
    catalog = CatalogService(db_session)
    sales = SalesService(db_session)
    
    # Setup
    db_session.add(Config(key="cash_discount", value=0.10))
    ing = Ingredient(name="Insumo", unit="un", cost=100)
    prod = Product(name="Test Product", yield_amount=1, profit_margin=2.0, labor_cost=0.0, waste_rate=0.0) # Price $200
    db_session.add_all([ing, prod])
    db_session.flush()
    catalog.add_recipe_item(prod.id, ingredient_id=ing.id, quantity=1)
    db_session.commit()
    
    # Sale
    sales.add_to_order(table_number=10, product_id=prod.id, quantity=1)
    sale_id = sales.close_sale(table_number=10, payment_method="Cash")
    
    # Validate discount: 200 - 10% = 180
    sale = db_session.get(Sale, sale_id)
    assert sale.total_amount == 180.0
    
    # Change reality (inflation)
    ing.cost = 500.0 # Cost rises from 100 to 500
    prod.profit_margin = 3.0 # Margen sube de 2.0x a 3.0x
    db_session.commit()
    
    # The new price would be: (500) * 3 = $1500.
    # But the closed sale MUST keep $180 (price) and $100 (cost).
    order = db_session.query(Order).filter_by(sale_id=sale_id).first()
    assert order.snapshot_unit_price == 180.0
    assert order.snapshot_unit_cost == 100.0
    
    # The catalog does reflect the new cost
    assert catalog.get_product_cost(prod.id) == 500.0

from src.services.exceptions import CircularDependencyError

def test_e2e_circular_dependency_rejection(db_session):
    """
    E2E - UC5: Circular dependency prevention.
    """
    catalog = CatalogService(db_session)
    p1 = Product(name="A")
    p2 = Product(name="B")
    db_session.add_all([p1, p2])
    db_session.commit()

    # A depende de B
    catalog.add_recipe_item(p1.id, sub_product_id=p2.id, quantity=1)

    # Making B depend on A must fail
    with pytest.raises(CircularDependencyError) as exc:
        catalog.add_recipe_item(p2.id, sub_product_id=p1.id, quantity=1)

    assert "Cycle detected" in str(exc.value)

def test_e2e_total_sales_volume(db_session):
    """
    E2E - UC6: Verificar que el monto total vendido se acumule correctamente 
    across multiple transactions.
    """
    catalog = CatalogService(db_session)
    sales = SalesService(db_session)
    
    # 1. Configurar productos con precios fijos (Margen 1.0x para simplificar)
    # Product A: cost 100, margin 1.0 -> price 100
    ing_a = Ingredient(name="Insumo A", unit="un", cost=100)
    prod_a = Product(name="Product A", yield_amount=1, profit_margin=1.0, labor_cost=0.0, waste_rate=0.0)
    
    # Product B: cost 50, margin 2.0x -> price 100
    ing_b = Ingredient(name="Insumo B", unit="un", cost=50)
    prod_b = Product(name="Product B", yield_amount=1, profit_margin=2.0, labor_cost=0.0, waste_rate=0.0)
    
    db_session.add_all([ing_a, ing_b, prod_a, prod_b])
    db_session.flush()
    catalog.add_recipe_item(prod_a.id, ingredient_id=ing_a.id, quantity=1)
    catalog.add_recipe_item(prod_b.id, ingredient_id=ing_b.id, quantity=1)
    db_session.commit()

    # 2. Transaction 1: 2 units of Product A (total: 200)
    # Use Card to avoid automatic cash discounts and validate the base amount
    sales.add_to_order(table_number=1, product_id=prod_a.id, quantity=2)
    sale_id_1 = sales.close_sale(table_number=1, payment_method="Card")
    
    # 3. Transaction 2: 3 units of Product B (total: 300)
    sales.add_to_order(table_number=2, product_id=prod_b.id, quantity=3)
    sale_id_2 = sales.close_sale(table_number=2, payment_method="Card")

    # 4. Verify individual amounts
    sale_1 = db_session.get(Sale, sale_id_1)
    sale_2 = db_session.get(Sale, sale_id_2)
    
    assert sale_1.total_amount == 200.0
    assert sale_2.total_amount == 300.0

    # 5. Verify the total sold volume in the system
    total_recaudado = db_session.query(Sale.total_amount).all()
    suma_total = sum(amount[0] for amount in total_recaudado)
    
    assert suma_total == 500.0
