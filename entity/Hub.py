class Hub:

    def __init__(self, hub_id, hub_name, location):
        self.__hub_id = hub_id
        self.__hub_name = hub_name
        self.__location = location

    def get_hub_id(self):
        return self.__hub_id

    def set_hub_id(self, hub_id):
        self.__hub_id = hub_id

    def get_hub_name(self):
        return self.__hub_name

    def set_hub_name(self, hub_name):
        self.__hub_name = hub_name

    def get_location(self):
        return self.__location

    def set_location(self, location):
        self.__location = location