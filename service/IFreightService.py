
from abc import ABC, abstractmethod
from decimal import Decimal


class IFreightService(ABC):

    @abstractmethod
    def calculate_freight_charge(
        self,
        weight: Decimal
    ) -> Decimal:
        """Calculate freight charge using the applicable weight slab."""
        pass
