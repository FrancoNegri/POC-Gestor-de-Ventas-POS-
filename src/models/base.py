from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base
from src.config import settings

Base = declarative_base()
engine = create_engine(settings.DATABASE_URL, echo=False)
Session = sessionmaker(bind=engine)
