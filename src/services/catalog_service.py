from src.models import Product, Recipe, Ingredient
from .exceptions import CircularDependencyError
import math

class CatalogService:
    def __init__(self, session):
        self.session = session

    def get_product_cost(self, product_id, _cache=None):
        """
        Calculates the total cost of a product by summing its ingredients and sub-products.
        Recursive to support nested recipes.
        Uses memoization (cache) to avoid redundant calculations.
        """
        if _cache is None:
            _cache = {}
            
        if product_id in _cache:
            return _cache[product_id]

        product = self.session.get(Product, product_id)
        if not product:
            return 0.0

        # If it has NO recipe items but EXISTS as an Ingredient, use the ingredient cost
        if not product.recipe_items:
            name_lower = product.name.lower()
            ing = next(
                (i for i in self.session.query(Ingredient).all() if i.name.lower() == name_lower),
                None,
            )
            if ing:
                return ing.cost

        total_cost = 0.0
        for item in product.recipe_items:
            if item.ingredient_id:
                total_cost += (item.ingredient.cost * item.quantity)
            elif item.sub_product_id:
                # Recursive call to get the sub-product cost using the same cache
                sub_cost = self.get_product_cost(item.sub_product_id, _cache=_cache)
                total_cost += (sub_cost * item.quantity)
        
        # Unit cost is the total recipe cost divided by its yield
        if product.yield_amount <= 0:
            result = 0.0
        else:
            result = total_cost / product.yield_amount
            
        _cache[product_id] = result
        return result

    def get_recipe_breakdown(self, product_id):
        """
        Returns a list of dictionaries with the cost breakdown of a recipe.
        [{id, type, name, quantity, unit, unit_cost, subtotal}]
        """
        product = self.get_product_by_id(product_id)
        if not product:
            return []

        # Local cache for the entire breakdown calculation
        cache = {}
        breakdown = []
        for item in product.recipe_items:
            if item.ingredient_id:
                unit_cost = item.ingredient.cost
                breakdown.append({
                    "id": item.id,
                    "type": "Ingrediente",
                    "name": item.ingredient.name,
                    "quantity": item.quantity,
                    "unit": item.ingredient.unit,
                    "unit_cost": unit_cost,
                    "subtotal": unit_cost * item.quantity
                })
            elif item.sub_product_id:
                # Use memoized version to get sub-product cost
                unit_cost = self.get_product_cost(item.sub_product_id, _cache=cache)
                breakdown.append({
                    "id": item.id,
                    "type": "Sub-Producto",
                    "name": item.sub_product.name,
                    "quantity": item.quantity,
                    "unit": item.sub_product.yield_unit,
                    "unit_cost": unit_cost,
                    "subtotal": unit_cost * item.quantity
                })
        return breakdown

    def remove_recipe_item(self, recipe_id):
        """
        Deletes a specific recipe item.
        """
        item = self.session.get(Recipe, recipe_id)
        if item:
            self.session.delete(item)
            self.session.commit()
            return True
        return False

    def get_suggested_price(self, product_id, _cache=None):
        """
        Calculates the suggested price based on:
        Price = MROUND((Cost * (1 + Labor + Merma)) * Margin, 100)
        (Nearest 100, half away from zero)
        """
        product = self.session.get(Product, product_id)
        cost = self.get_product_cost(product_id, _cache=_cache)
        
        # 1. Base cost with extras (labor + merma)
        total_cost_with_extras = cost * (1 + product.labor_cost + product.waste_rate)
        
        # 2. Apply profit multiplier (e.g., 3.45)
        raw_price = total_cost_with_extras * product.profit_margin
        
        # 3. MROUND to the nearest 100 pesos
        # Equivalent to Excel's MROUND(x, 100)
        return float(math.floor(raw_price / 100.0 + 0.5) * 100.0)

    def get_product_by_id(self, product_id):
        """
        Retrieves a product by its ID.
        """
        return self.session.get(Product, product_id)

    def get_active_salable_products(self):
        """
        Returns all active products that are NOT intermediate sub-recipes.
        Used for the POS dashboard.
        Sorted by display_order, then by name.
        """
        return self.session.query(Product).filter_by(is_active=True, is_intermediate=False).order_by(Product.display_order, Product.name).all()

    def get_all_active_products(self):
        """
        Returns all active products, including sub-recipes.
        Used for the catalog management UI.
        Sorted by display_order, then by name.
        """
        return self.session.query(Product).filter_by(is_active=True).order_by(Product.display_order, Product.name).all()

    def create_product_with_recipe(self, name, yield_amount, yield_unit, profit_margin, is_intermediate, recipe_items, labor_cost=0.85, waste_rate=0.1):
        """
        Creates a new product and its associated recipe items in a single transaction.
        recipe_items is a list of dicts: {"type": "Ingrediente"|"Sub-Producto", "id": id, "qty": qty}
        """
        from .exceptions import ValidationError
        
        if yield_amount <= 0:
            raise ValidationError("Yield amount must be greater than 0")
            
        if self.session.query(Product).filter_by(name=name).first() or \
           self.session.query(Ingredient).filter_by(name=name).first():
            raise ValidationError(f"A resource with name '{name}' already exists.")

        # Validate cycles for all sub-products before creating anything
        # (Though for a NEW product, a cycle is only possible if it refers to itself, 
        # but let's be safe if ID was somehow known or for future-proofing edit logic)
        for item in recipe_items:
            if item["type"] == "Sub-Producto":
                # We don't have new_p.id yet, but we can't have a cycle with a non-existent product 
                # UNLESS it's a self-reference by name (not handled by ID-based DFS yet)
                pass

        new_p = Product(
            name=name, 
            yield_amount=yield_amount, 
            yield_unit=yield_unit,
            profit_margin=profit_margin, 
            labor_cost=labor_cost,
            waste_rate=waste_rate,
            is_intermediate=is_intermediate
        )
        self.session.add(new_p)
        self.session.flush()

        for item in recipe_items:
            if item["type"] == "Ingrediente":
                self.add_recipe_item(new_p.id, item["qty"], ingredient_id=item["id"])
            else:
                self.add_recipe_item(new_p.id, item["qty"], sub_product_id=item["id"])
        
        self.session.commit()
        return new_p

    def get_product_dependents(self, product_id):
        """
        Returns a list of active products that use this product as a sub-recipe.
        """
        dependent_ids = {
            r.product_id
            for r in self.session.query(Recipe).filter_by(sub_product_id=product_id).all()
        }
        return [
            p for p in self.session.query(Product).filter_by(is_active=True).all()
            if p.id in dependent_ids
        ]

    def delete_product(self, product_id):
        """
        Performs a soft-delete of a product.
        Not allowed if used as a sub-product in any active recipe.
        """
        product = self.session.get(Product, product_id)
        if not product:
            return None

        # Check if this product is used in any other recipe
        from .exceptions import EntityInUseError
        dependent_ids = {
            r.product_id
            for r in self.session.query(Recipe).filter_by(sub_product_id=product_id).all()
        }
        dependents = [
            p for p in self.session.query(Product).filter_by(is_active=True).all()
            if p.id in dependent_ids
        ]

        if dependents:
            names = ", ".join([p.name for p in dependents])
            raise EntityInUseError(f"No se puede eliminar '{product.name}' porque se usa en: {names}")

        product.is_active = False
        self.session.flag_updated(product)
        self.session.commit()
        return product

    def add_recipe_item(self, product_id, quantity, ingredient_id=None, sub_product_id=None):
        """
        Adds an item to the recipe, validating that no cycles exist.
        """
        if sub_product_id:
            # Explicit cycle detection: adding B to A is forbidden if A is reachable from B.
            if self._is_reachable(sub_product_id, product_id):
                raise CircularDependencyError(
                    f"Cycle detected: adding sub-product {sub_product_id} to product {product_id} would create a circular reference."
                )

        new_item = Recipe(
            product_id=product_id,
            ingredient_id=ingredient_id,
            sub_product_id=sub_product_id,
            quantity=quantity
        )
        self.session.add(new_item)
        self.session.commit()
        return new_item

    def _is_reachable(self, start_id, target_id, visited=None):
        """
        Private helper to check if target_id is reachable from start_id in the recipe graph.
        Uses Depth-First Search (DFS).
        """
        if visited is None:
            visited = set()
        
        if start_id == target_id:
            return True
        
        if start_id in visited:
            return False
        
        visited.add(start_id)
        product = self.session.get(Product, start_id)
        if not product:
            return False
            
        for item in product.recipe_items:
            if item.sub_product_id:
                if self._is_reachable(item.sub_product_id, target_id, visited):
                    return True
        
        return False
