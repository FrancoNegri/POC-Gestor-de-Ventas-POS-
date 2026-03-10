import pytest
from src.services.config_service import ConfigService
from src.models import Config
from src.config import settings

def test_get_config_default(db_session):
    service = ConfigService(db_session)
    # Should get the default from settings.py
    discount = service.get_config("cash_discount")
    assert discount == settings.CASH_DISCOUNT

def test_set_and_get_config(db_session):
    service = ConfigService(db_session)
    service.set_config("cash_discount", 0.15)
    
    # Check in DB directly
    config_db = db_session.query(Config).filter_by(key="cash_discount").first()
    assert config_db.value == 0.15
    
    # Check via service
    discount = service.get_config("cash_discount")
    assert discount == 0.15

def test_get_cash_discount_helper(db_session):
    service = ConfigService(db_session)
    service.set_config("cash_discount", 0.20)
    assert service.get_cash_discount() == 0.20

def test_get_config_custom_default(db_session):
    service = ConfigService(db_session)
    val = service.get_config("non_existent", default=999.0)
    assert val == 999.0
