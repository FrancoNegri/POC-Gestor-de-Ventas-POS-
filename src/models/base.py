from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

Base = declarative_base()
engine = create_engine('sqlite:///sales_manager.db', echo=False)
Session = sessionmaker(bind=engine)
