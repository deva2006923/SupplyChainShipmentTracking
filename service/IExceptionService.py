
from abc import ABC, abstractmethod

from entity.ExceptionCase import ExceptionCase


class IExceptionService(ABC):

    @abstractmethod
    def open_exception(
        self,
        exception_case: ExceptionCase
    ) -> ExceptionCase:
        """Open an exception for a delayed shipment."""
        pass

    @abstractmethod
    def resolve_exception(
        self,
        exception_id: int
    ) -> bool:
        """Resolve an existing exception case."""
        pass
