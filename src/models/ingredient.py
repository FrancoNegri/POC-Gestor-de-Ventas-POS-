from sqlalchemy import Column, Integer, String, Float, Boolean
from .base import Base

class Ingredient(Base):
    """
    Representa un ingrediente básico con su costo unitario.
    Se utiliza para calcular los costos totales de las recetas.
    """
    __tablename__ = 'ingredients'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    unit = Column(String, nullable=False) # gr, kg, ml, lt, unidades
    cost = Column(Float, nullable=False) # Costo por unidad de medida
    
    # Nuevos campos de categorización y procedencia
    category = Column(String, nullable=True) # Frutas, Verduras, Lácteos, etc.
    location = Column(String, nullable=True) # Calle 11, Proveedor X, etc.
    
    # Soft delete
    is_active = Column(Boolean, default=True)

    def __repr__(self):
        return f"<Ingredient(name='{self.name}', cost={self.cost})>"
