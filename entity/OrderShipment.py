class OrderShipment:

    def __init__(self, order_id, shipment_id):
        self.__order_id = order_id
        self.__shipment_id = shipment_id

    def get_order_id(self):
        return self.__order_id

    def set_order_id(self, order_id):
        self.__order_id = order_id

    def get_shipment_id(self):
        return self.__shipment_id

    def set_shipment_id(self, shipment_id):
        self.__shipment_id = shipment_id