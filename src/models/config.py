from sqlalchemy import Column, Integer, String, Float
from .base import Base

class Config(Base):
    """
    Parámetros de configuración global del sistema.
    Ejemplos: 'cash_discount', 'tax_rate'.
    """
    __tablename__ = 'config'
    id = Column(Integer, primary_key=True)
    key = Column(String, unique=True, nullable=False)
    value = Column(Float, nullable=False)

    def __repr__(self):
        return f"<Config(key='{self.key}', value={self.value})>"
