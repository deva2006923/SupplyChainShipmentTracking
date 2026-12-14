
import unittest
from decimal import Decimal
from datetime import datetime
from types import SimpleNamespace
from unittest.mock import patch

from service.ServiceImplementations import (
    CustomerOrderService,
    ShipmentService,
    ScanEventService,
    FreightService,
    ExceptionService
)

from entity.Customer import Customer
from entity.CustomerOrder import CustomerOrder
from entity.Carrier import Carrier
from entity.Shipment import Shipment
from entity.ScanEvent import ScanEvent
from entity.ExceptionCase import ExceptionCase

from exception.BusinessRuleException import BusinessRuleException


class TestServiceImplementations(unittest.TestCase):

    @patch("service.ServiceImplementations.MongoLogDAO.log_activity")
    @patch("service.ServiceImplementations.SupplyChainDAO.create_customer")
    def test_create_customer(self, mock_create, mock_log):
        customer = Customer(
            None, "Test Customer", "test@example.com",
            "9876543210", "Chennai"
        )

        mock_create.return_value = customer

        result = CustomerOrderService().create_customer(customer)

        self.assertIs(result, customer)
        mock_log.assert_called_once()

    @patch("service.ServiceImplementations.MongoLogDAO.log_activity")
    @patch("service.ServiceImplementations.SupplyChainDAO.create_order")
    def test_create_order(self, mock_create, mock_log):
        order = CustomerOrder(
            None, 1, datetime.now(), 2.5, False
        )

        mock_create.return_value = order

        result = CustomerOrderService().create_order(order)

        self.assertIs(result, order)
        mock_log.assert_called_once()

    @patch("service.ServiceImplementations.MongoLogDAO.log_activity")
    @patch("service.ServiceImplementations.SupplyChainDAO.create_carrier")
    def test_create_carrier(self, mock_create, mock_log):
        carrier = Carrier(
            None, "Test Carrier", "9876543210",
            "carrier@example.com", True
        )

        mock_create.return_value = carrier

        result = ShipmentService().create_carrier(carrier)

        self.assertIs(result, carrier)
        mock_log.assert_called_once()

    @patch("service.ServiceImplementations.MongoLogDAO.log_activity")
    @patch("service.ServiceImplementations.SupplyChainDAO.create_shipment")
    @patch("service.ServiceImplementations.SupplyChainDAO.get_orders")
    @patch("service.ServiceImplementations.SupplyChainDAO.get_carrier")
    def test_create_shipment_with_certified_carrier(
        self, mock_carrier, mock_orders, mock_create, mock_log
    ):
        shipment = Shipment(
            None, 1, 1, 2, "TEST100",
            datetime.now(), datetime.now(),
            None, "Created"
        )

        mock_carrier.return_value = SimpleNamespace(
            fragile_certified=True
        )

        mock_orders.return_value = [
            SimpleNamespace(order_id=1, is_fragile=True)
        ]

        mock_create.return_value = shipment

        result = ShipmentService().create_shipment(
            shipment, [1]
        )

        self.assertIs(result, shipment)
        mock_log.assert_called_once()

    @patch("service.ServiceImplementations.SupplyChainDAO.get_orders")
    @patch("service.ServiceImplementations.SupplyChainDAO.get_carrier")
    def test_fragile_order_rejects_uncertified_carrier(
        self, mock_carrier, mock_orders
    ):
        shipment = Shipment(
            None, 1, 1, 2, "TEST101",
            datetime.now(), datetime.now(),
            None, "Created"
        )

        mock_carrier.return_value = SimpleNamespace(
            fragile_certified=False
        )

        mock_orders.return_value = [
            SimpleNamespace(order_id=1, is_fragile=True)
        ]

        with self.assertRaises(BusinessRuleException):
            ShipmentService().create_shipment(shipment, [1])

    # BR1: Valid scan sequence

    @patch("service.ServiceImplementations.MongoLogDAO.log_activity")
    @patch("service.ServiceImplementations.SupplyChainDAO.record_scan")
    @patch("service.ServiceImplementations.SupplyChainDAO.get_shipment")
    @patch("service.ServiceImplementations.SupplyChainDAO.open_overdue_exceptions")
    def test_valid_scan_sequence(
        self, mock_overdue, mock_get, mock_record, mock_log
    ):
        mock_get.return_value = SimpleNamespace(
            shipment_status="Created"
        )

        scan = ScanEvent(
            None, 1, 1, datetime.now(), "InTransit"
        )

        mock_record.return_value = scan

        result = ScanEventService().record_scan(scan)

        self.assertIs(result, scan)
        mock_record.assert_called_once()
        self.assertEqual(scan.scan_status, "InTransit")

    # BR1: Invalid transitions must not be saved

    @patch("service.ServiceImplementations.SupplyChainDAO.record_scan")
    @patch("service.ServiceImplementations.SupplyChainDAO.get_shipment")
    @patch("service.ServiceImplementations.SupplyChainDAO.open_overdue_exceptions")
    def test_invalid_scan_transitions_are_not_saved(
        self, mock_overdue, mock_get, mock_record
    ):
        invalid_transitions = [
            ("Created", "Delivered"),          # Skipping statuses
            ("InTransit", "InTransit"),         # Repeated status
            ("OutForDelivery", "InTransit"),    # Backward status
            ("OutForDelivery", "Created"),      # Backward to first status
            ("Created", "OutForDelivery")       # Skipping InTransit
        ]

        service = ScanEventService()

        for current_status, new_status in invalid_transitions:
            with self.subTest(
                current=current_status,
                new=new_status
            ):
                mock_get.return_value = SimpleNamespace(
                    shipment_status=current_status
                )

                scan = ScanEvent(
                    None, 1, 1, datetime.now(), new_status
                )

                with self.assertRaises(BusinessRuleException):
                    service.record_scan(scan)

                mock_record.assert_not_called()

    # BR1: Status aliases

    def test_status_alias_normalization(self):
        self.assertEqual(
            ScanEventService.normalize_status("Picked Up"),
            "InTransit"
        )

        self.assertEqual(
            ScanEventService.normalize_status("In Transit"),
            "InTransit"
        )

        self.assertEqual(
            ScanEventService.normalize_status("Out For Delivery"),
            "OutForDelivery"
        )

    def test_status_aliases_follow_valid_sequence(self):
        self.assertEqual(
            ScanEventService.validate_transition(
                "Created", "Picked Up"
            ),
            "InTransit"
        )

        self.assertEqual(
            ScanEventService.validate_transition(
                "InTransit", "Out For Delivery"
            ),
            "OutForDelivery"
        )

    # BR1: Delivered shipment protection

    @patch("service.ServiceImplementations.SupplyChainDAO.get_shipment")
    @patch("service.ServiceImplementations.SupplyChainDAO.open_overdue_exceptions")
    def test_delivered_shipment_cannot_be_modified(
        self, mock_overdue, mock_get
    ):
        mock_get.return_value = SimpleNamespace(
            shipment_status="Delivered"
        )

        scan = ScanEvent(
            None, 1, 1, datetime.now(), "Delivered"
        )

        with self.assertRaises(BusinessRuleException):
            ScanEventService().record_scan(scan)

    # Freight service tests

    def test_freight_calculation(self):
        freight = FreightService([
            (Decimal("5"), Decimal("100")),
            (Decimal("10"), Decimal("180")),
            (Decimal("20"), Decimal("300"))
        ])

        self.assertEqual(
            freight.calculate_freight_charge(Decimal("3")),
            Decimal("100")
        )

        self.assertEqual(
            freight.calculate_freight_charge(Decimal("8")),
            Decimal("180")
        )

    def test_freight_rejects_invalid_weight(self):
        freight = FreightService([
            (Decimal("5"), Decimal("100"))
        ])

        with self.assertRaises(BusinessRuleException):
            freight.calculate_freight_charge(Decimal("0"))

    def test_freight_requires_configured_slabs(self):
        freight = FreightService()

        with self.assertRaises(BusinessRuleException):
            freight.calculate_freight_charge(Decimal("2"))

    # Exception service tests

    @patch("service.ServiceImplementations.MongoLogDAO.log_activity")
    @patch("service.ServiceImplementations.SupplyChainDAO.open_exception")
    def test_open_exception(self, mock_open, mock_log):
        exception_case = ExceptionCase(
            None, 1, "Delivery Delay",
            "Shipment delayed", datetime.now(), None
        )

        mock_open.return_value = exception_case

        result = ExceptionService().open_exception(exception_case)

        self.assertIs(result, exception_case)
        mock_log.assert_called_once()

    @patch("service.ServiceImplementations.MongoLogDAO.log_activity")
    @patch("service.ServiceImplementations.SupplyChainDAO.resolve_exception")
    def test_resolve_exception(self, mock_resolve, mock_log):
        mock_resolve.return_value = True

        result = ExceptionService().resolve_exception(1)

        self.assertTrue(result)
        mock_log.assert_called_once()


if __name__ == "__main__":
    unittest.main(verbosity=2)
