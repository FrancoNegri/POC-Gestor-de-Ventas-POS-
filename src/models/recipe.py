from sqlalchemy import Column, Integer, ForeignKey, Float
from sqlalchemy.orm import relationship
from .base import Base

class Recipe(Base):
    """
    Join table defining the components of a product.
    Un producto puede estar compuesto por:
    - Ingredientes base (materia prima)
    - Sub-productos (otras recetas anidadas)
    """
    __tablename__ = 'recipes'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False)
    
    # Composition sources (mutually exclusive: use one or the other)
    ingredient_id = Column(Integer, ForeignKey('ingredients.id'), nullable=True)
    sub_product_id = Column(Integer, ForeignKey('products.id'), nullable=True)
    
    quantity = Column(Float, nullable=False) # Cantidad usada en esta receta
    
    # Relaciones
    product = relationship("Product", foreign_keys=[product_id], back_populates="recipe_items")
    ingredient = relationship("Ingredient", foreign_keys=[ingredient_id])
    sub_product = relationship("Product", foreign_keys=[sub_product_id])

    def __repr__(self):
        return f"<Recipe(product_id={self.product_id}, qty={self.quantity})>"
