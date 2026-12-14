
from abc import ABC, abstractmethod

from entity.Customer import Customer
from entity.CustomerOrder import CustomerOrder


class ICustomerOrderService(ABC):

    @abstractmethod
    def create_customer(self, customer: Customer) -> Customer:
        """Register a new customer."""
        pass

    @abstractmethod
    def create_order(self, order: CustomerOrder) -> CustomerOrder:
        """Create an order for a customer."""
        pass
