import pytest
from src.models.base import Base, AppSession
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from tests.performance_utils import seed_mock_data

@pytest.fixture(scope="function")
def db_session():
    """
    Crea una base de datos SQLite en memoria para cada test.
    Esto asegura aislamiento total entre ejecuciones.
    """
    engine = create_engine("sqlite:///:memory:")
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine, class_=AppSession)
    session = Session()
    
    yield session
    
    session.close()
    Base.metadata.drop_all(engine)

@pytest.fixture(scope="function")
def db_session_with_data(db_session):
    """
    Provides a session pre-seeded with a realistic dataset (Ingredients, Products, Recipes).
    Used for performance and E2E business flow tests.
    """
    seed_mock_data(db_session)
    return db_session
