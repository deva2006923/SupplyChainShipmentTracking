
from exception.NotFoundException import NotFoundException


class ExceptionCaseNotFoundException(NotFoundException):

    def __init__(self, exception_id):
        super().__init__("Exception case", exception_id)
