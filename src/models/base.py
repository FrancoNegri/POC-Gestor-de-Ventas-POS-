from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base, Session as _BaseSession
from src.config import settings


class AppSession(_BaseSession):
    """SQLAlchemy session with a flag_updated() no-op for API parity with SheetsSession."""

    def flag_updated(self, obj):
        pass  # SQLAlchemy tracks dirty objects automatically via its instrumentation


Base = declarative_base()
engine = create_engine(settings.DATABASE_URL, echo=False)
Session = sessionmaker(bind=engine, class_=AppSession)
