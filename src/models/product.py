from sqlalchemy import Column, Integer, String, Float, Boolean
from sqlalchemy.orm import relationship
from .base import Base

class Product(Base):
    """
    Representa un producto de venta final o una sub-receta.
    The price is dynamic and computed as: (RecipeCost / Yield) * (1 + Margin).
    """
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    
    # Costing parameters
    yield_amount = Column(Float, default=1.0, nullable=False) # How much a recipe yields (e.g.: 10 units)
    yield_unit = Column(String, default="pc.", nullable=False) # e.g., "kg", "pc.", "tray"
    profit_margin = Column(Float, default=1.0, nullable=False) # Multiplicador de ganancia (ej: 2.0 para duplicar)
    labor_cost = Column(Float, default=0.0, nullable=False) # % de mano de obra (ej: 0.85 para 85%)
    waste_rate = Column(Float, default=0.0, nullable=False) # % de merma (ej: 0.1 para 10%)
    
    # Flags operativos
    is_active = Column(Boolean, default=True) # Soft Delete / Archivo
    is_intermediate = Column(Boolean, default=False) # Is it a sub-recipe or a final salable product?
    display_order = Column(Integer, default=9999) # Display order in the catalog
    
    # Relaciones
    # Un producto tiene una receta (compuesta por ingredientes base o sub-productos)
    recipe_items = relationship(
        "Recipe", 
        back_populates="product", 
        cascade="all, delete-orphan",
        primaryjoin="Product.id == Recipe.product_id"
    )

    def __repr__(self):
        return f"<Product(name='{self.name}', margin={self.profit_margin})>"
