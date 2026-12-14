
from exception.NotFoundException import NotFoundException


class OrderNotFoundException(NotFoundException):

    def __init__(self, order_id):
        super().__init__("Order", order_id)
