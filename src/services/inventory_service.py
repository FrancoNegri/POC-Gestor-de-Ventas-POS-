from src.models import Ingredient, Recipe

class InventoryService:
    def __init__(self, session):
        self.session = session

    def create_ingredient(self, name, unit, total_price, total_qty, category=None, location=None):
        """
        Calcula el costo unitario y crea un ingrediente.
        """
        if total_qty <= 0:
            raise ValueError("La cantidad comprada debe ser mayor a 0")
        
        unit_cost = total_price / total_qty
        
        new_i = Ingredient(
            name=name,
            unit=unit,
            cost=unit_cost,
            category=category,
            location=location
        )
        self.session.add(new_i)
        self.session.commit()
        return new_i

    def delete_ingredient(self, ingredient_id):
        """
        Realiza un soft-delete de un ingrediente. 
        No se permite si se usa en alguna receta activa.
        """
        # Verificar uso en recetas
        usage = self.session.query(Recipe).filter_by(ingredient_id=ingredient_id).count()
        if usage > 0:
            raise Exception("El ingrediente está siendo usado en receta")
        
        ingredient = self.session.get(Ingredient, ingredient_id)
        if ingredient:
            ingredient.is_active = False
            self.session.commit()
        return ingredient
