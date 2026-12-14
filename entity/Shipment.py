class Shipment:

    def __init__(self, shipment_id, carrier_id, origin_hub_id,
                 destination_hub_id, tracking_number, shipment_date,
                 expected_delivery_date, delivered_at, shipment_status):

        self.__shipment_id = shipment_id
        self.__carrier_id = carrier_id
        self.__origin_hub_id = origin_hub_id
        self.__destination_hub_id = destination_hub_id
        self.__tracking_number = tracking_number
        self.__shipment_date = shipment_date
        self.__expected_delivery_date = expected_delivery_date
        self.__delivered_at = delivered_at
        self.__shipment_status = shipment_status

    def get_shipment_id(self):
        return self.__shipment_id

    def set_shipment_id(self, shipment_id):
        self.__shipment_id = shipment_id

    def get_carrier_id(self):
        return self.__carrier_id

    def set_carrier_id(self, carrier_id):
        self.__carrier_id = carrier_id

    def get_origin_hub_id(self):
        return self.__origin_hub_id

    def set_origin_hub_id(self, origin_hub_id):
        self.__origin_hub_id = origin_hub_id

    def get_destination_hub_id(self):
        return self.__destination_hub_id

    def set_destination_hub_id(self, destination_hub_id):
        self.__destination_hub_id = destination_hub_id

    def get_tracking_number(self):
        return self.__tracking_number

    def set_tracking_number(self, tracking_number):
        self.__tracking_number = tracking_number

    def get_shipment_date(self):
        return self.__shipment_date

    def set_shipment_date(self, shipment_date):
        self.__shipment_date = shipment_date

    def get_expected_delivery_date(self):
        return self.__expected_delivery_date

    def set_expected_delivery_date(self, expected_delivery_date):
        self.__expected_delivery_date = expected_delivery_date

    def get_delivered_at(self):
        return self.__delivered_at

    def set_delivered_at(self, delivered_at):
        self.__delivered_at = delivered_at

    def get_shipment_status(self):
        return self.__shipment_status

    def set_shipment_status(self, shipment_status):
        self.__shipment_status = shipment_status