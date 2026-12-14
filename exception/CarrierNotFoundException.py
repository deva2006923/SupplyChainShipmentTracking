
from exception.NotFoundException import NotFoundException


class CarrierNotFoundException(NotFoundException):

    def __init__(self, carrier_id):
        super().__init__("Carrier", carrier_id)
