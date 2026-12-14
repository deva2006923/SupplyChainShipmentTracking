
from entity.Customer import Customer
from entity.CustomerOrder import CustomerOrder
from entity.Carrier import Carrier
from entity.Shipment import Shipment
from entity.ScanEvent import ScanEvent
from entity.ExceptionCase import ExceptionCase

from util.DBConnUtil import DBConnUtil
from exception.BusinessRuleException import BusinessRuleException


class SupplyChainDAO:

    @staticmethod
    def create_customer(customer):
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO Customer
                (customer_name, email, phone, address)
                OUTPUT INSERTED.customer_id
                VALUES (?, ?, ?, ?)
                """,
                customer.get_customer_name(),
                customer.get_email(),
                customer.get_phone(),
                customer.get_address()
            )

            customer_id = cursor.fetchone()[0]
            connection.commit()
            customer.set_customer_id(customer_id)
            return customer

        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def create_order(order):
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO CustomerOrder
                (customer_id, order_date, weight, is_fragile)
                OUTPUT INSERTED.order_id
                VALUES (?, ?, ?, ?)
                """,
                order.get_customer_id(),
                order.get_order_date(),
                order.get_weight(),
                order.get_is_fragile()
            )

            order_id = cursor.fetchone()[0]
            connection.commit()
            order.set_order_id(order_id)
            return order

        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def create_carrier(carrier):
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO Carrier
                (carrier_name, contact_number, email, fragile_certified)
                OUTPUT INSERTED.carrier_id
                VALUES (?, ?, ?, ?)
                """,
                carrier.get_carrier_name(),
                carrier.get_contact_number(),
                carrier.get_email(),
                carrier.get_fragile_certified()
            )

            carrier_id = cursor.fetchone()[0]
            connection.commit()
            carrier.set_carrier_id(carrier_id)
            return carrier

        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def get_carrier(carrier_id):
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT carrier_id, fragile_certified
                FROM Carrier
                WHERE carrier_id = ?
                """,
                carrier_id
            )
            return cursor.fetchone()

        finally:
            connection.close()

    @staticmethod
    def get_orders(order_ids):
        if not order_ids:
            return []

        placeholders = ",".join("?" for _ in order_ids)
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                f"""
                SELECT order_id, weight, is_fragile
                FROM CustomerOrder
                WHERE order_id IN ({placeholders})
                """,
                tuple(order_ids)
            )
            return cursor.fetchall()

        finally:
            connection.close()

    @staticmethod
    def create_shipment(shipment, order_ids):
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()

            cursor.execute(
                """
                SELECT fragile_certified
                FROM Carrier
                WHERE carrier_id = ?
                """,
                shipment.get_carrier_id()
            )
            carrier = cursor.fetchone()

            if carrier is None:
                return None

            placeholders = ",".join("?" for _ in order_ids)

            cursor.execute(
                f"""
                SELECT order_id, is_fragile
                FROM CustomerOrder
                WHERE order_id IN ({placeholders})
                """,
                tuple(order_ids)
            )
            orders = cursor.fetchall()

            if len(orders) != len(set(order_ids)):
                raise ValueError("One or more orders do not exist.")

            has_fragile_order = any(
                bool(order.is_fragile) for order in orders
            )

            if has_fragile_order and not bool(carrier.fragile_certified):
                raise ValueError(
                    "Carrier is not certified for fragile goods."
                )

            cursor.execute(
                """
                INSERT INTO Shipment
                (
                    carrier_id,
                    origin_hub_id,
                    destination_hub_id,
                    tracking_number,
                    shipment_date,
                    expected_delivery_date,
                    delivered_at,
                    shipment_status
                )
                OUTPUT INSERTED.shipment_id
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                """,
                shipment.get_carrier_id(),
                shipment.get_origin_hub_id(),
                shipment.get_destination_hub_id(),
                shipment.get_tracking_number(),
                shipment.get_shipment_date(),
                shipment.get_expected_delivery_date(),
                shipment.get_delivered_at(),
                shipment.get_shipment_status()
            )

            shipment_id = cursor.fetchone()[0]

            for order_id in order_ids:
                cursor.execute(
                    """
                    INSERT INTO OrderShipment
                    (order_id, shipment_id)
                    VALUES (?, ?)
                    """,
                    order_id,
                    shipment_id
                )

            connection.commit()
            shipment.set_shipment_id(shipment_id)
            return shipment

        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def get_shipment(shipment_id):
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                SELECT shipment_id, shipment_status,
                       expected_delivery_date, delivered_at
                FROM Shipment
                WHERE shipment_id = ?
                """,
                shipment_id
            )
            return cursor.fetchone()

        finally:
            connection.close()

    @staticmethod
    def record_scan(scan_event):
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()

            # Update only if the shipment is not already Delivered.
            # This check and the scan insertion share one transaction.
            cursor.execute(
                """
                UPDATE Shipment
                SET shipment_status = ?,
                    delivered_at =
                        CASE WHEN ? = 'Delivered'
                             THEN ? ELSE delivered_at END
                WHERE shipment_id = ?
                  AND shipment_status <> 'Delivered'
                """,
                scan_event.scan_status,
                scan_event.scan_status,
                scan_event.scan_time,
                scan_event.shipment_id
            )

            if cursor.rowcount == 0:
                raise BusinessRuleException(
                    "Delivered shipments cannot be modified "
                    "or receive new scan events."
                )

            # Insert the scan only after the shipment update succeeds.
            cursor.execute(
                """
                INSERT INTO ScanEvent
                (shipment_id, hub_id, scan_time, scan_status)
                OUTPUT INSERTED.scan_event_id
                VALUES (?, ?, ?, ?)
                """,
                scan_event.shipment_id,
                scan_event.hub_id,
                scan_event.scan_time,
                scan_event.scan_status
            )

            scan_id = cursor.fetchone()[0]

            connection.commit()
            scan_event.scan_event_id = scan_id
            return scan_event

        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def update_shipment_status(shipment_id, status):
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE Shipment
                SET shipment_status = ?
                WHERE shipment_id = ?
                  AND shipment_status <> 'Delivered'
                """,
                status,
                shipment_id
            )

            updated = cursor.rowcount > 0
            connection.commit()
            return updated

        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def open_exception(exception_case):
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO ExceptionCase
                (
                    shipment_id,
                    exception_type,
                    exception_description,
                    opened_at,
                    resolved_at
                )
                OUTPUT INSERTED.exception_id
                VALUES (?, ?, ?, ?, ?)
                """,
                exception_case.get_shipment_id(),
                exception_case.get_exception_type(),
                exception_case.get_exception_description(),
                exception_case.get_opened_at(),
                exception_case.get_resolved_at()
            )

            exception_id = cursor.fetchone()[0]
            connection.commit()
            exception_case.set_exception_id(exception_id)
            return exception_case

        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def resolve_exception(exception_id):
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                UPDATE ExceptionCase
                SET resolved_at = SYSDATETIME()
                WHERE exception_id = ?
                  AND resolved_at IS NULL
                """,
                exception_id
            )

            updated = cursor.rowcount > 0
            connection.commit()
            return updated

        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()

    @staticmethod
    def open_overdue_exceptions():
        connection = DBConnUtil.get_sql_connection()

        try:
            cursor = connection.cursor()
            cursor.execute(
                """
                INSERT INTO ExceptionCase
                (
                    shipment_id,
                    exception_type,
                    exception_description,
                    opened_at
                )
                SELECT
                    s.shipment_id,
                    'Delivery Delay',
                    'Shipment is more than 24 hours past ETA.',
                    SYSDATETIME()
                FROM Shipment s
                WHERE s.expected_delivery_date <
                      DATEADD(HOUR, -24, SYSDATETIME())
                  AND s.delivered_at IS NULL
                  AND NOT EXISTS
                  (
                      SELECT 1
                      FROM ExceptionCase e
                      WHERE e.shipment_id = s.shipment_id
                        AND e.exception_type = 'Delivery Delay'
                        AND e.resolved_at IS NULL
                  )
                """
            )

            inserted_count = cursor.rowcount
            connection.commit()
            return inserted_count

        except Exception:
            connection.rollback()
            raise
        finally:
            connection.close()
