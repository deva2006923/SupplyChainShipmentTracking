
import unittest

from exception import (
    BusinessRuleException,
    CustomerNotFoundException,
    OrderNotFoundException,
    ShipmentNotFoundException,
    CarrierNotFoundException,
    HubNotFoundException,
    ExceptionCaseNotFoundException
)


class TestCustomExceptions(unittest.TestCase):

    def test_business_rule_exception(self):
        with self.assertRaises(BusinessRuleException):
            raise BusinessRuleException("Invalid business operation")

    def test_customer_not_found(self):
        with self.assertRaises(CustomerNotFoundException):
            raise CustomerNotFoundException(101)

    def test_order_not_found(self):
        with self.assertRaises(OrderNotFoundException):
            raise OrderNotFoundException(201)

    def test_shipment_not_found(self):
        with self.assertRaises(ShipmentNotFoundException):
            raise ShipmentNotFoundException(301)

    def test_carrier_not_found(self):
        with self.assertRaises(CarrierNotFoundException):
            raise CarrierNotFoundException(401)

    def test_hub_not_found(self):
        with self.assertRaises(HubNotFoundException):
            raise HubNotFoundException(501)

    def test_exception_case_not_found(self):
        with self.assertRaises(ExceptionCaseNotFoundException):
            raise ExceptionCaseNotFoundException(601)


if __name__ == "__main__":
    unittest.main(verbosity=2)
