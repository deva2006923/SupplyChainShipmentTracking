
from exception.NotFoundException import NotFoundException


class HubNotFoundException(NotFoundException):

    def __init__(self, hub_id):
        super().__init__("Hub", hub_id)
