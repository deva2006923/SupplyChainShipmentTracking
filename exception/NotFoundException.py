
from exception.BaseAppException import BaseAppException


class NotFoundException(BaseAppException):
    """Base exception for records that cannot be found."""

    def __init__(self, entity_name, entity_id):
        self.entity_name = entity_name
        self.entity_id = entity_id

        message = (
            f"{entity_name} with ID {entity_id} was not found"
        )

        super().__init__(message)
