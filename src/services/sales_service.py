from src.models import Order, Sale, Product, Config
from .catalog_service import CatalogService
from .exceptions import NoOpenOrdersError
from src.config import settings
from sqlalchemy.orm import joinedload
from datetime import datetime, UTC

class SalesService:
    def __init__(self, session):
        self.session = session
        self.catalog = CatalogService(session)

    def get_open_orders(self):
        """
        Returns all open (unclosed) orders.
        """
        return self.session.query(Order).filter_by(is_closed=0).all()

    def get_sales_history(self):
        """
        Returns all closed sales, ordered by date descending.
        """
        return self.session.query(Sale).order_by(Sale.sale_date.desc()).all()

    def get_sales_summary(self):
        """
        Calculates a summary of all sales: total revenue, profit, and payment methods.
        """
        sales = self.get_sales_history()
        summary = {
            "total_revenue": 0.0,
            "total_profit": 0.0,
            "cash_total": 0.0,
            "digital_total": 0.0,
            "count": len(sales)
        }
        
        for s in sales:
            summary["total_revenue"] += s.total_amount
            if s.payment_method == "Efectivo":
                summary["cash_total"] += s.total_amount
            else:
                summary["digital_total"] += s.total_amount
            
            # Profit calculation from items' snapshots
            for item in s.items:
                if item.snapshot_unit_price is not None and item.snapshot_unit_cost is not None:
                    ganancia_unit = item.snapshot_unit_price - item.snapshot_unit_cost
                    summary["total_profit"] += (ganancia_unit * item.quantity)
                    
        return summary

    def add_to_order(self, table_number, product_id, quantity):
        """
        Adds a product to an open account.
        """
        from .exceptions import ValidationError
        if quantity <= 0:
            raise ValidationError("Quantity must be greater than 0")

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
        Removes an item from an open account.
        """
        order = self.session.get(Order, order_id)
        if order and order.is_closed == 0:
            self.session.delete(order)
            self.session.commit()
            return True
        return False

    def close_sale(self, table_number, payment_method, extra_discount_pct=0):
        """
        Closes all orders for a table, takes snapshots of data, and creates a Sale.
        Includes an optional manual extra discount percentage.
        """
        open_orders = self.session.query(Order).filter_by(
            table_number=table_number, 
            is_closed=0
        ).all()
        
        if not open_orders:
            raise NoOpenOrdersError("No open orders found for this table")

        # 1. Calculate global discount (e.g., if cash)
        cash_discount = 0.0
        if payment_method == "Efectivo":
            config = self.session.query(Config).filter_by(key="cash_discount").first()
            cash_discount = config.value if config else settings.CASH_DISCOUNT
        
        # Total percentual discount (additive)
        total_discount_factor = cash_discount + (extra_discount_pct / 100.0)

        # 2. Process items and freeze values
        total_sale_amount = 0.0
        for o in open_orders:
            prod = self.session.get(Product, o.product_id)
            
            # Snapshots
            o.snapshot_product_name = prod.name
            o.snapshot_unit_cost = self.catalog.get_product_cost(prod.id)
            
            # Price with discount applied
            base_price = self.catalog.get_suggested_price(prod.id)
            o.snapshot_unit_price = base_price * (1 - total_discount_factor)
            
            o.is_closed = 1
            total_sale_amount += (o.snapshot_unit_price * o.quantity)

        # 3. Create sale header
        new_sale = Sale(
            total_amount=total_sale_amount,
            payment_method=payment_method,
            extra_discount=int(extra_discount_pct),
            sale_date=datetime.now(UTC)
        )
        self.session.add(new_sale)
        self.session.flush() # To get the ID

        # Link orders to the sale
        for o in open_orders:
            o.sale_id = new_sale.id
        
        self.session.commit()
        return new_sale.id

    def reopen_sale(self, sale_id):
        """
        Reverts a sale, voiding it and releasing the orders.
        """
        sale = self.session.get(Sale, sale_id)
        if not sale:
            return False
        
        # Get linked orders
        orders = self.session.query(Order).filter_by(sale_id=sale_id).all()
        for o in orders:
            o.is_closed = 0
            o.sale_id = None
            # Optionally clear snapshots
            o.snapshot_unit_price = None
            o.snapshot_unit_cost = None
        
        self.session.delete(sale)
        self.session.commit()
        return True
