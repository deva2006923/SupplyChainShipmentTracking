
import unittest
from decimal import Decimal

from service.ServiceImplementations import FreightService
from exception.BusinessRuleException import BusinessRuleException


class TestFreightConfiguration(unittest.TestCase):

    def setUp(self):
        self.freight = FreightService.from_config()

    def test_first_slab(self):
        self.assertEqual(
            self.freight.calculate_freight_charge(Decimal("5")),
            Decimal("100")
        )

    def test_second_slab(self):
        self.assertEqual(
            self.freight.calculate_freight_charge(Decimal("7")),
            Decimal("180")
        )

    def test_third_slab(self):
        self.assertEqual(
            self.freight.calculate_freight_charge(Decimal("15")),
            Decimal("300")
        )

    def test_exact_slab_boundaries(self):
        self.assertEqual(
            self.freight.calculate_freight_charge(Decimal("10")),
            Decimal("180")
        )

        self.assertEqual(
            self.freight.calculate_freight_charge(Decimal("20")),
            Decimal("300")
        )

    def test_weight_above_configured_limit(self):
        with self.assertRaises(BusinessRuleException):
            self.freight.calculate_freight_charge(Decimal("21"))

    def test_zero_weight(self):
        with self.assertRaises(BusinessRuleException):
            self.freight.calculate_freight_charge(Decimal("0"))

    def test_negative_weight(self):
        with self.assertRaises(BusinessRuleException):
            self.freight.calculate_freight_charge(Decimal("-2"))


if __name__ == "__main__":
    unittest.main(verbosity=2)
