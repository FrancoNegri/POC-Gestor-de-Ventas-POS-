import pytest
from src.models import Ingredient, Product, Recipe
from src.services.catalog_service import CatalogService

def test_recipe_item_unit_association(db_session):
    """
    Verifica que un ítem de receta mantenga la relación con la unidad del ingrediente.
    """
    # 1. Crear ingrediente con unidad específica
    harina = Ingredient(name="Harina 000", unit="kg", cost=500.0)
    db_session.add(harina)
    db_session.commit()
    
    # 2. Crear producto
    pan = Product(name="Pan Casero", yield_amount=1.0)
    db_session.add(pan)
    db_session.commit()
    
    # 3. Vincular en receta
    catalog_service = CatalogService(db_session)
    catalog_service.add_recipe_item(pan.id, quantity=0.5, ingredient_id=harina.id)
    
    # 4. Validar que podemos recuperar la unidad desde la receta
    recipe_item = db_session.query(Recipe).filter_by(product_id=pan.id).first()
    assert recipe_item.ingredient.unit == "kg"
    assert recipe_item.quantity == 0.5
    # Representación lógica: "0.5 kg de Harina 000"
