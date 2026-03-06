class BusinessError(Exception):
    """Base class for all domain-specific errors in the Panaderia application."""
    def __init__(self, message: str):
        self.message = message
        super().__init__(self.message)

class ValidationError(BusinessError):
    """Raised when provided data violates business rules or constraints."""
    pass

class EntityInUseError(BusinessError):
    """Raised when an entity cannot be deleted or modified because it is currently in use."""
    pass

class CircularDependencyError(BusinessError):
    """Raised when a recipe composition would create a circular reference."""
    pass

class NoOpenOrdersError(BusinessError):
    """Raised when attempting to close a sale with no open orders."""
    pass

class EntityNotFoundError(BusinessError):
    """Raised when a requested entity does not exist."""
    pass
