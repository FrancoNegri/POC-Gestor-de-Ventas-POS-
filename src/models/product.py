from sqlalchemy import Column, Integer, String, Float, Boolean
from sqlalchemy.orm import relationship
from .base import Base

class Product(Base):
    """
    Representa un producto de venta final o una sub-receta.
    El precio es dinámico y se calcula como: (CostoReceta / Yield) * (1 + Margin).
    """
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    
    # Parámetros de Costeo
    yield_amount = Column(Float, default=1.0, nullable=False) # Cuánto rinde una receta (ej: 10 unidades)
    yield_unit = Column(String, default="unid.", nullable=False) # e.g., "kg", "unid.", "bandeja"
    profit_margin = Column(Float, default=1.0, nullable=False) # Multiplicador de ganancia (ej: 2.0 para duplicar)
    labor_cost = Column(Float, default=0.0, nullable=False) # % de mano de obra (ej: 0.85 para 85%)
    waste_rate = Column(Float, default=0.0, nullable=False) # % de merma (ej: 0.1 para 10%)
    
    # Flags operativos
    is_active = Column(Boolean, default=True) # Soft Delete / Archivo
    is_intermediate = Column(Boolean, default=False) # ¿Es una sub-receta o producto final de venta?
    display_order = Column(Integer, default=9999) # Orden de visualización en el catálogo
    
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
