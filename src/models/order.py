from sqlalchemy import Column, Integer, ForeignKey, DateTime, Float, String
from sqlalchemy.orm import relationship
from datetime import datetime
from .base import Base

class Order(Base):
    """
    Ítems de pedidos abiertos e históricos.
    Incluye Snapshotting para inmutabilidad del historial.
    """
    __tablename__ = 'orders'
    id = Column(Integer, primary_key=True)
    table_number = Column(Integer, nullable=False)
    product_id = Column(Integer, ForeignKey('products.id'), nullable=True) # Puede ser nulo si el producto se borra (Snapshot persiste)
    quantity = Column(Integer, default=1)
    is_closed = Column(Integer, default=0) # 0: Abierto, 1: Cerrado/Vendido
    sale_id = Column(Integer, ForeignKey('sales.id'), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # Snapshot Histórico (se llena al cerrar la venta)
    snapshot_product_name = Column(String, nullable=True)
    snapshot_unit_price = Column(Float, nullable=True) # Precio final de venta (con descuento aplicado si lo hubo)
    snapshot_unit_cost = Column(Float, nullable=True) # Costo de producción en ese momento
    
    # Relaciones
    product = relationship("Product")
    # Sale se maneja en sale.py (items)

    def __repr__(self):
        return f"<Order(table={self.table_number}, product={self.snapshot_product_name})>"
