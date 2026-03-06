from src.models import Order, Sale, Product, Config
from .catalog_service import CatalogService
from sqlalchemy.orm import joinedload
from datetime import datetime, UTC

class SalesService:
    def __init__(self, session):
        self.session = session
        self.catalog = CatalogService(session)

    def add_to_order(self, table_number, product_id, quantity):
        """
        Agrega un producto a una cuenta abierta.
        """
        new_order = Order(
            table_number=table_number,
            product_id=product_id,
            quantity=quantity,
            is_closed=0,
            created_at=datetime.now(UTC)
        )
        self.session.add(new_order)
        self.session.commit()
        return new_order.id

    def remove_from_order(self, order_id):
        """
        Elimina un ítem de una cuenta abierta.
        """
        order = self.session.get(Order, order_id)
        if order and order.is_closed == 0:
            self.session.delete(order)
            self.session.commit()
            return True
        return False

    def close_sale(self, table_number, payment_method):
        """
        Cobra todos los pedidos de una mesa, congela (Snapshot) los datos y crea la Sale.
        """
        open_orders = self.session.query(Order).filter_by(
            table_number=table_number, 
            is_closed=0
        ).all()
        
        if not open_orders:
            raise Exception("No hay pedidos abiertos para cobrar")

        # 1. Calcular descuento global (ej: si es efectivo)
        discount = 0.0
        if payment_method == "Efectivo":
            config = self.session.query(Config).filter_by(key="cash_discount").first()
            if config:
                discount = config.value # ej: 0.1 para 10%

        # 2. Procesar ítems y congelar valores
        total_sale_amount = 0.0
        for o in open_orders:
            prod = self.session.get(Product, o.product_id)
            
            # Snapshots
            o.snapshot_product_name = prod.name
            o.snapshot_unit_cost = self.catalog.get_product_cost(prod.id)
            
            # Precio con descuento aplicado
            base_price = self.catalog.get_suggested_price(prod.id)
            o.snapshot_unit_price = base_price * (1 - discount)
            
            o.is_closed = 1
            total_sale_amount += (o.snapshot_unit_price * o.quantity)

        # 3. Crear cabecera de venta
        new_sale = Sale(
            total_amount=total_sale_amount,
            payment_method=payment_method,
            sale_date=datetime.now(UTC)
        )
        self.session.add(new_sale)
        self.session.flush() # Para obtener el ID

        # Vincular órdenes a la venta
        for o in open_orders:
            o.sale_id = new_sale.id
        
        self.session.commit()
        return new_sale.id

    def reopen_sale(self, sale_id):
        """
        Revierte un cobro, anulando la venta y liberando los pedidos.
        """
        sale = self.session.get(Sale, sale_id)
        if not sale:
            return False
        
        # Obtener los pedidos vinculados
        orders = self.session.query(Order).filter_by(sale_id=sale_id).all()
        for o in orders:
            o.is_closed = 0
            o.sale_id = None
            # Opcionalmente limpiar snapshots
            o.snapshot_unit_price = None
            o.snapshot_unit_cost = None
        
        self.session.delete(sale)
        self.session.commit()
        return True
