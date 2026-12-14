class Carrier:

    def __init__(self, carrier_id, carrier_name, contact_number, email):
        self.__carrier_id = carrier_id
        self.__carrier_name = carrier_name
        self.__contact_number = contact_number
        self.__email = email

    def get_carrier_id(self):
        return self.__carrier_id

    def set_carrier_id(self, carrier_id):
        self.__carrier_id = carrier_id

    def get_carrier_name(self):
        return self.__carrier_name

    def set_carrier_name(self, carrier_name):
        self.__carrier_name = carrier_name

    def get_contact_number(self):
        return self.__contact_number

    def set_contact_number(self, contact_number):
        self.__contact_number = contact_number

    def get_email(self):
        return self.__email

    def set_email(self, email):
        self.__email = email