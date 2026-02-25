from sqlalchemy import Column, Integer, String, Float, ForeignKey, DateTime
from sqlalchemy.orm import relationship, sessionmaker, declarative_base
from sqlalchemy import create_engine
from datetime import datetime

Base = declarative_base()
engine = create_engine('sqlite:///sales_manager.db', echo=False)
Session = sessionmaker(bind=engine)

class Ingredient(Base):
    """
    Representa un ingrediente básico con su costo unitario.
    Se utiliza para calcular los costos totales de las recetas.
    """
    __tablename__ = 'ingredients'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    unit = Column(String, nullable=False)
    cost = Column(Float, nullable=False)

class Product(Base):
    """
    Representa un producto final a la venta.
    Contiene el precio de venta y está vinculado a una receta (lista de ingredientes).
    """
    __tablename__ = 'products'
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)
    price = Column(Float, nullable=False)
    recipe = relationship("Recipe", back_populates="product", cascade="all, delete-orphan")

class Recipe(Base):
    """
    Tabla intermedia que define la cantidad de un ingrediente necesaria para un producto.
    Permite el cálculo de costos de producción.
    """
    __tablename__ = 'recipes'
    id = Column(Integer, primary_key=True)
    product_id = Column(Integer, ForeignKey('products.id'))
    ingredient_id = Column(Integer, ForeignKey('ingredients.id'))
    quantity = Column(Float, nullable=False)
    
    product = relationship("Product", back_populates="recipe")
    ingredient = relationship("Ingredient")

class Order(Base):
    """
    Representa un ítem dentro de un pedido actual o histórico.
    Vincula productos a una mesa y, una vez cerrada, a una venta específica.
    """
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    table_number = Column(Integer, nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'))
    quantity = Column(Integer, default=1)
    is_closed = Column(Integer, default=0)  # 0: Open, 1: Closed
    sale_id = Column(Integer, ForeignKey('sales.id'), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)

class Sale(Base):
    """
    Registro de una transacción finalizada.
    Almacena el monto total, el método de pago y la fecha de la venta.
    """
    __tablename__ = 'sales'
    id = Column(Integer, primary_key=True)
    total_amount = Column(Float, nullable=False)
    payment_method = Column(String, nullable=False, default="Efectivo")
    sale_date = Column(DateTime, default=datetime.utcnow)
    items = relationship("Order", backref="sale")

def init_db():
    """
    Inicializa la base de datos SQLite creando todas las tablas definidas.
    """
    Base.metadata.create_all(engine)

if __name__ == "__main__":
    init_db()
    print("Database initialized.")
