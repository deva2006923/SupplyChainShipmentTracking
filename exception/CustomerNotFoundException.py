
from exception.NotFoundException import NotFoundException


class CustomerNotFoundException(NotFoundException):

    def __init__(self, customer_id):
        super().__init__("Customer", customer_id)
