from sqlalchemy import Column, Integer, Float, String, DateTime
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base

class Sale(Base):
    """
    Cabecera de la transacción finalizada.
    """
    __tablename__ = 'sales'
    id = Column(Integer, primary_key=True)
    total_amount = Column(Float, nullable=False)
    payment_method = Column(String, nullable=False, default="Efectivo")
    extra_discount = Column(Integer, default=0, nullable=False) # % de descuento extra manual
    sale_date = Column(DateTime, default=datetime.utcnow)
    
    # Items de esta venta
    items = relationship("Order", backref="sale")

    def __repr__(self):
        return f"<Sale(id={self.id}, total={self.total_amount})>"
