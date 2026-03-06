from .base import Base, engine, Session
from .ingredient import Ingredient
from .product import Product
from .recipe import Recipe
from .order import Order
from .sale import Sale
from .config import Config

def init_db():
    """
    Inicializa la base de datos con el nuevo esquema.
    """
    Base.metadata.create_all(engine)
