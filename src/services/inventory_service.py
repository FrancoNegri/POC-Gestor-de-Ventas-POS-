from src.models import Ingredient, Recipe
from .exceptions import ValidationError, EntityInUseError

class InventoryService:
    def __init__(self, session):
        self.session = session

    def create_ingredient(self, name, unit, total_price, total_qty, category=None, location=None):
        """
        Calculates unit cost and creates an ingredient.
        """
        if total_qty <= 0:
            raise ValidationError("Purchased quantity must be greater than 0")
        
        # Check for name collision in both tables
        from src.models import Product
        if self.session.query(Ingredient).filter_by(name=name).first() or \
           self.session.query(Product).filter_by(name=name).first():
            raise ValidationError(f"A resource with name '{name}' already exists.")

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

    def get_all_active_ingredients(self):
        """
        Returns all active ingredients.
        """
        return self.session.query(Ingredient).filter_by(is_active=True).all()

    def get_ingredient_by_name(self, name):
        """
        Retrieves an ingredient by its name.
        """
        return self.session.query(Ingredient).filter_by(name=name, is_active=True).first()

    def get_ingredient_by_id(self, ingredient_id):
        """
        Retrieves an ingredient by its ID.
        """
        return self.session.get(Ingredient, ingredient_id)

    def update_ingredient(self, ingredient_id, name=None, unit=None, cost=None, category=None, location=None):
        """
        Updates an ingredient's properties.
        """
        ingredient = self.session.get(Ingredient, ingredient_id)
        if not ingredient:
            raise ValidationError("Ingredient not found")
        
        if name is not None and name != ingredient.name:
            # Check for name collision in both tables
            from src.models import Product
            if self.session.query(Ingredient).filter_by(name=name).first() or \
               self.session.query(Product).filter_by(name=name).first():
                raise ValidationError(f"A resource with name '{name}' already exists.")
            ingredient.name = name
        if unit is not None:
            ingredient.unit = unit
        if cost is not None:
            ingredient.cost = float(cost)
        if category is not None:
            ingredient.category = category
        if location is not None:
            ingredient.location = location

        self.session.flag_updated(ingredient)
        self.session.commit()
        return ingredient

    def delete_ingredient(self, ingredient_id):
        """
        Performs a soft-delete of an ingredient.
        Not allowed if used in any active recipe.
        """
        # Verify usage in recipes
        usage = self.session.query(Recipe).filter_by(ingredient_id=ingredient_id).count()
        if usage > 0:
            raise EntityInUseError("The ingredient is currently used in a recipe")
        
        ingredient = self.session.get(Ingredient, ingredient_id)
        if ingredient:
            ingredient.is_active = False
            self.session.flag_updated(ingredient)
            self.session.commit()
        return ingredient
