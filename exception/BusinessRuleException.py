
from exception.BaseAppException import BaseAppException


class BusinessRuleException(BaseAppException):
    """Raised when an application business rule is violated."""

    def __init__(self, message="Business rule violation"):
        super().__init__(message)
