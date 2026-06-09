from src.models import Config
from src.config import settings

class ConfigService:
    def __init__(self, session):
        self.session = session

    def get_config(self, key, default=None):
        """
        Retrieves a configuration value by key.
        Returns the default value if the key does not exist.
        """
        config = self.session.query(Config).filter_by(key=key).first()
        if config:
            return config.value
        
        # If not in DB, try to find it in settings class
        if default is None:
            # Try to map key to settings attribute (uppercase)
            attr_name = key.upper()
            if hasattr(settings, attr_name):
                return getattr(settings, attr_name)
        
        return default

    def set_config(self, key, value):
        """
        Updates or creates a configuration entry.
        """
        config = self.session.query(Config).filter_by(key=key).first()
        if config:
            config.value = float(value)
            self.session.flag_updated(config)
        else:
            config = Config(key=key, value=float(value))
            self.session.add(config)

        self.session.commit()
        return config

    def get_cash_discount(self):
        """
        Helper for the 'cash_discount' key.
        """
        return self.get_config("cash_discount", settings.CASH_DISCOUNT)
