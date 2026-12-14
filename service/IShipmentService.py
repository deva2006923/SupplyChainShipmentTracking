
from abc import ABC, abstractmethod

from entity.Carrier import Carrier
from entity.Shipment import Shipment


class IShipmentService(ABC):

    @abstractmethod
    def create_carrier(self, carrier: Carrier) -> Carrier:
        """Register a carrier."""
        pass

    @abstractmethod
    def create_shipment(
        self,
        shipment: Shipment,
        order_ids: list[int]
    ) -> Shipment:
        """Create a shipment and link its orders."""
        pass
