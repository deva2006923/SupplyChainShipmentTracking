class ExceptionCase:

    def __init__(self, exception_id, shipment_id, exception_type,
                 exception_description, opened_at, resolved_at):

        self.__exception_id = exception_id
        self.__shipment_id = shipment_id
        self.__exception_type = exception_type
        self.__exception_description = exception_description
        self.__opened_at = opened_at
        self.__resolved_at = resolved_at

    def get_exception_id(self):
        return self.__exception_id

    def set_exception_id(self, exception_id):
        self.__exception_id = exception_id

    def get_shipment_id(self):
        return self.__shipment_id

    def set_shipment_id(self, shipment_id):
        self.__shipment_id = shipment_id

    def get_exception_type(self):
        return self.__exception_type

    def set_exception_type(self, exception_type):
        self.__exception_type = exception_type

    def get_exception_description(self):
        return self.__exception_description

    def set_exception_description(self, exception_description):
        self.__exception_description = exception_description

    def get_opened_at(self):
        return self.__opened_at

    def set_opened_at(self, opened_at):
        self.__opened_at = opened_at

    def get_resolved_at(self):
        return self.__resolved_at

    def set_resolved_at(self, resolved_at):
        self.__resolved_at = resolved_at