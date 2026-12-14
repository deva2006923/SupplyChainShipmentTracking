
from exception.NotFoundException import NotFoundException


class ShipmentNotFoundException(NotFoundException):

    def __init__(self, shipment_id):
        super().__init__("Shipment", shipment_id)
