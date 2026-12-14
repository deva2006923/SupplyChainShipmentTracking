class CustomerOrder:

    def __init__(self, order_id, customer_id, order_date, weight, is_fragile):
        self.__order_id = order_id
        self.__customer_id = customer_id
        self.__order_date = order_date
        self.__weight = weight
        self.__is_fragile = is_fragile

    def get_order_id(self):
        return self.__order_id

    def set_order_id(self, order_id):
        self.__order_id = order_id

    def get_customer_id(self):
        return self.__customer_id

    def set_customer_id(self, customer_id):
        self.__customer_id = customer_id

    def get_order_date(self):
        return self.__order_date

    def set_order_date(self, order_date):
        self.__order_date = order_date

    def get_weight(self):
        return self.__weight

    def set_weight(self, weight):
        self.__weight = weight

    def get_is_fragile(self):
        return self.__is_fragile

    def set_is_fragile(self, is_fragile):
        self.__is_fragile = is_fragile