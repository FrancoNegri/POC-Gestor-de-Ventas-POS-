import pytest
from src.services.sales_service import SalesService
from src.services.exceptions import NoOpenOrdersError

def test_close_sale_no_open_orders_raises_no_open_orders_error(db_session):
    """Test that closing a sale for a table with no open orders raises a NoOpenOrdersError."""
    service = SalesService(db_session)
    with pytest.raises(NoOpenOrdersError) as excinfo:
        service.close_sale(99, "Cash")
    assert "no open orders" in str(excinfo.value).lower()
