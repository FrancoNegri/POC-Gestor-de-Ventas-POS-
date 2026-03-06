from src.models import Product, Recipe, Ingredient

class CatalogService:
    def __init__(self, session):
        self.session = session

    def get_product_cost(self, product_id, visited=None):
        """
        Calcula el costo total de un producto sumando sus ingredientes y sub-productos.
        Es recursivo para soportar recetas anidadas.
        """
        if visited is None:
            visited = set()
        
        if product_id in visited:
            raise Exception("Ciclo detectado en la receta")
        
        visited.add(product_id)
        
        product = self.session.get(Product, product_id)
        if not product:
            return 0.0

        total_cost = 0.0
        for item in product.recipe_items:
            if item.ingredient_id:
                total_cost += (item.ingredient.cost * item.quantity)
            elif item.sub_product_id:
                # Llamada recursiva para obtener el costo del sub-producto
                sub_cost = self.get_product_cost(item.sub_product_id, visited.copy())
                total_cost += (sub_cost * item.quantity)
        
        # El costo unitario es el costo total de la receta dividido su rendimiento
        return total_cost / product.yield_amount

    def get_suggested_price(self, product_id):
        """
        Calcula el precio sugerido basado en el costo y el margen de ganancia.
        Precio = Costo * (1 + Margen)
        """
        product = self.session.get(Product, product_id)
        cost = self.get_product_cost(product_id)
        return cost * (1 + product.profit_margin)

    def add_recipe_item(self, product_id, quantity, ingredient_id=None, sub_product_id=None):
        """
        Agrega un ítem a la receta validando que no existan ciclos.
        """
        if sub_product_id:
            # Validar ciclos: Si agregamos B a A, B no debe depender de A.
            try:
                # Intentamos calcular el costo de B, pero diciendo que ya visitamos A.
                # Si el cálculo toca A, disparará la excepción de ciclo.
                self.get_product_cost(sub_product_id, visited={product_id})
            except Exception as e:
                if "Ciclo detectado" in str(e):
                    raise Exception("Ciclo detectado: no puedes agregar este sub-producto")
                raise e

        new_item = Recipe(
            product_id=product_id,
            ingredient_id=ingredient_id,
            sub_product_id=sub_product_id,
            quantity=quantity
        )
        self.session.add(new_item)
        self.session.commit()
        return new_item
