
from abc import ABC, abstractmethod

from entity.ScanEvent import ScanEvent


class IScanEventService(ABC):

    @abstractmethod
    def record_scan(self, scan_event: ScanEvent) -> ScanEvent:
        """Record a shipment scan at a hub."""
        pass

    @abstractmethod
    def update_shipment_status(
        self,
        shipment_id: int,
        shipment_status: str
    ) -> bool:
        """Update the current shipment status."""
        pass
