import os
from pathlib import Path
from dotenv import load_dotenv

# Load .env file if it exists
load_dotenv()

class Settings:
    PROJECT_NAME: str = "Panaderia Sales Manager"
    
    # Base directory
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    
    # Database
    # Default to sqlite:///sales_manager.db if not provided in .env
    DATABASE_URL: str = os.getenv("DATABASE_URL", "sqlite:///sales_manager.db")
    
    # Business Defaults
    DEFAULT_PROFIT_MARGIN: float = float(os.getenv("DEFAULT_PROFIT_MARGIN", "1.0"))
    CASH_DISCOUNT: float = float(os.getenv("CASH_DISCOUNT", "0.1"))

settings = Settings()
