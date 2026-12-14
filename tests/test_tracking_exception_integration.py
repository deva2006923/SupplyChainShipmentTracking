
import unittest
import uuid
from datetime import datetime, timedelta
from unittest.mock import patch

from entity.Customer import Customer
from entity.CustomerOrder import CustomerOrder
from entity.Shipment import Shipment
from entity.ScanEvent import ScanEvent
from entity.ExceptionCase import ExceptionCase

from dao.SupplyChainDAO import SupplyChainDAO
from service.ServiceImplementations import (
    ScanEventService,
    ExceptionService
)
from exception.BusinessRuleException import BusinessRuleException
from util.DBConnUtil import DBConnUtil


class TestTrackingExceptionIntegration(unittest.TestCase):

    def setUp(self):
        self.customer_id = None
        self.order_id = None
        self.shipment_id = None
        self.exception_id = None

        unique_id = uuid.uuid4().hex[:10]

        customer = Customer(
            None,
            "Tracking Integration Customer",
            f"tracking_{unique_id}@example.com",
            "9876543210",
            "Chennai"
        )

        created_customer = SupplyChainDAO.create_customer(customer)
        self.customer_id = created_customer.get_customer_id()

        order = CustomerOrder(
            None,
            self.customer_id,
            datetime.now(),
            2.5,
            False
        )

        created_order = SupplyChainDAO.create_order(order)
        self.order_id = created_order.get_order_id()

        shipment = Shipment(
            None,
            1,
            1,
            2,
            f"TRACK-{unique_id}",
            datetime.now(),
            datetime.now() + timedelta(days=3),
            None,
            "Created"
        )

        created_shipment = SupplyChainDAO.create_shipment(
            shipment,
            [self.order_id]
        )

        self.shipment_id = created_shipment.get_shipment_id()

    def tearDown(self):
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()

            if self.shipment_id is not None:
                cursor.execute(
                    "DELETE FROM ScanEvent WHERE shipment_id = ?",
                    self.shipment_id
                )

                cursor.execute(
                    "DELETE FROM ExceptionCase WHERE shipment_id = ?",
                    self.shipment_id
                )

                cursor.execute(
                    "DELETE FROM OrderShipment WHERE shipment_id = ?",
                    self.shipment_id
                )

                cursor.execute(
                    "DELETE FROM Shipment WHERE shipment_id = ?",
                    self.shipment_id
                )

            if self.order_id is not None:
                cursor.execute(
                    "DELETE FROM OrderShipment WHERE order_id = ?",
                    self.order_id
                )

                cursor.execute(
                    "DELETE FROM CustomerOrder WHERE order_id = ?",
                    self.order_id
                )

            if self.customer_id is not None:
                cursor.execute(
                    "DELETE FROM Customer WHERE customer_id = ?",
                    self.customer_id
                )

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

    def test_tracking_sequence_and_delivered_protection(self):
        service = ScanEventService()

        scan_statuses = [
            "InTransit",
            "OutForDelivery",
            "Delivered"
        ]

        with patch.object(
            SupplyChainDAO,
            "open_overdue_exceptions",
            return_value=0
        ):
            for status in scan_statuses:
                scan = ScanEvent(
                    None,
                    self.shipment_id,
                    1,
                    datetime.now(),
                    status
                )

                result = service.record_scan(scan)
                self.assertIsNotNone(result.scan_event_id)

        shipment = SupplyChainDAO.get_shipment(self.shipment_id)

        self.assertEqual(shipment.shipment_status, "Delivered")
        self.assertIsNotNone(shipment.delivered_at)

        with self.assertRaises(BusinessRuleException):
            service.update_shipment_status(
                self.shipment_id,
                "InTransit"
            )

        print("\nTracking sequence test passed.")
        print("Shipment ID:", self.shipment_id)
        print("Final status:", shipment.shipment_status)

    def test_dao_rejects_scan_for_delivered_shipment(self):
        # Directly mark the shipment as Delivered.
        updated = SupplyChainDAO.update_shipment_status(
            self.shipment_id,
            "Delivered"
        )

        self.assertTrue(updated)

        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM ScanEvent
                WHERE shipment_id = ?
                """,
                self.shipment_id
            )

            initial_count = cursor.fetchone()[0]

        finally:
            connection.close()

        # Attempt to insert a scan directly through the DAO.
        scan = ScanEvent(
            None,
            self.shipment_id,
            1,
            datetime.now(),
            "InTransit"
        )

        with self.assertRaises(BusinessRuleException):
            SupplyChainDAO.record_scan(scan)

        # Confirm that no scan was inserted.
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT COUNT(*)
                FROM ScanEvent
                WHERE shipment_id = ?
                """,
                self.shipment_id
            )

            final_count = cursor.fetchone()[0]

        finally:
            connection.close()

        self.assertEqual(initial_count, final_count)

        # Confirm that the shipment remains Delivered.
        shipment = SupplyChainDAO.get_shipment(self.shipment_id)

        self.assertEqual(shipment.shipment_status, "Delivered")

        print("\nDirect DAO delivered protection test passed.")
        print("New scan insertion rejected.")
        print("Shipment status remains Delivered.")

    def test_exception_open_and_resolve(self):
        service = ExceptionService()

        exception_case = ExceptionCase(
            None,
            self.shipment_id,
            "Integration Test Exception",
            "Temporary exception integration test",
            datetime.now(),
            None
        )

        created_exception = service.open_exception(exception_case)

        self.exception_id = created_exception.get_exception_id()

        self.assertIsNotNone(self.exception_id)

        resolved = service.resolve_exception(self.exception_id)

        self.assertTrue(resolved)

        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT resolved_at
                FROM ExceptionCase
                WHERE exception_id = ?
                """,
                self.exception_id
            )

            row = cursor.fetchone()

            self.assertIsNotNone(row)
            self.assertIsNotNone(row.resolved_at)

        finally:
            connection.close()

        print("\nException integration test passed.")
        print("Exception ID:", self.exception_id)
        print("Exception resolved successfully.")


if __name__ == "__main__":
    unittest.main(verbosity=2)
