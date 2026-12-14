
import unittest
import uuid
from datetime import datetime, timedelta

from entity.Customer import Customer
from entity.CustomerOrder import CustomerOrder
from entity.Shipment import Shipment

from dao.SupplyChainDAO import SupplyChainDAO
from util.DBConnUtil import DBConnUtil


class TestSupplyChainDAOIntegration(unittest.TestCase):

    customer_id = None
    order_id = None
    shipment_id = None

    def setUp(self):
        self.customer_id = None
        self.order_id = None
        self.shipment_id = None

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

    def test_create_customer_order_and_shipment(self):

        unique_id = uuid.uuid4().hex[:10]

        customer = Customer(
            None,
            "Integration Test Customer",
            f"test_{unique_id}@example.com",
            "9876543210",
            "Chennai"
        )

        created_customer = SupplyChainDAO.create_customer(
            customer
        )

        self.customer_id = created_customer.get_customer_id()

        self.assertIsNotNone(self.customer_id)

        order = CustomerOrder(
            None,
            self.customer_id,
            datetime.now(),
            2.5,
            True
        )

        created_order = SupplyChainDAO.create_order(order)

        self.order_id = created_order.get_order_id()

        self.assertIsNotNone(self.order_id)

        orders = SupplyChainDAO.get_orders([self.order_id])

        self.assertEqual(len(orders), 1)
        self.assertEqual(orders[0].order_id, self.order_id)
        self.assertTrue(bool(orders[0].is_fragile))

        carrier = SupplyChainDAO.get_carrier(1)

        self.assertIsNotNone(carrier)
        self.assertTrue(bool(carrier.fragile_certified))

        shipment_date = datetime.now()
        expected_date = shipment_date + timedelta(days=3)

        tracking_number = f"TEST-{unique_id}"

        shipment = Shipment(
            None,
            1,
            1,
            2,
            tracking_number,
            shipment_date,
            expected_date,
            None,
            "Created"
        )

        created_shipment = SupplyChainDAO.create_shipment(
            shipment,
            [self.order_id]
        )

        self.shipment_id = created_shipment.get_shipment_id()

        self.assertIsNotNone(self.shipment_id)

        saved_shipment = SupplyChainDAO.get_shipment(
            self.shipment_id
        )

        self.assertIsNotNone(saved_shipment)
        self.assertEqual(
            saved_shipment.shipment_status,
            "Created"
        )

        print("\nSQL DAO integration test passed.")
        print("Customer ID:", self.customer_id)
        print("Order ID:", self.order_id)
        print("Shipment ID:", self.shipment_id)


if __name__ == "__main__":
    unittest.main(verbosity=2)
