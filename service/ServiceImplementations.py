
from decimal import Decimal, InvalidOperation

from dao.SupplyChainDAO import SupplyChainDAO
from dao.MongoLogDAO import MongoLogDAO

from service.ICustomerOrderService import ICustomerOrderService
from service.IShipmentService import IShipmentService
from service.IScanEventService import IScanEventService
from service.IFreightService import IFreightService
from service.IExceptionService import IExceptionService

from exception.BusinessRuleException import BusinessRuleException
from exception.CarrierNotFoundException import CarrierNotFoundException
from exception.OrderNotFoundException import OrderNotFoundException
from exception.ShipmentNotFoundException import ShipmentNotFoundException
from exception.ExceptionCaseNotFoundException import (
    ExceptionCaseNotFoundException
)

from util.DBPropertyUtil import DBPropertyUtil


class CustomerOrderService(ICustomerOrderService):
    """Handles customer and customer-order operations."""

    def create_customer(self, customer):
        result = SupplyChainDAO.create_customer(customer)

        MongoLogDAO.log_activity(
            "CREATE_CUSTOMER",
            {
                "customer_id": result.get_customer_id(),
                "customer_name": result.get_customer_name()
            }
        )

        return result

    def create_order(self, order):
        if order.get_weight() <= 0:
            raise BusinessRuleException(
                "Order weight must be greater than zero."
            )

        result = SupplyChainDAO.create_order(order)

        MongoLogDAO.log_activity(
            "CREATE_ORDER",
            {
                "order_id": result.get_order_id(),
                "customer_id": result.get_customer_id()
            }
        )

        return result


class ShipmentService(IShipmentService):
    """Handles carrier creation and shipment operations."""

    def create_carrier(self, carrier):
        result = SupplyChainDAO.create_carrier(carrier)

        MongoLogDAO.log_activity(
            "CREATE_CARRIER",
            {
                "carrier_id": result.get_carrier_id(),
                "carrier_name": result.get_carrier_name()
            }
        )

        return result

    def create_shipment(self, shipment, order_ids):
        if not order_ids:
            raise BusinessRuleException(
                "A shipment must contain at least one order."
            )

        if len(order_ids) != len(set(order_ids)):
            raise BusinessRuleException(
                "Duplicate order IDs are not allowed."
            )

        carrier = SupplyChainDAO.get_carrier(
            shipment.get_carrier_id()
        )

        if carrier is None:
            raise CarrierNotFoundException(
                shipment.get_carrier_id()
            )

        orders = SupplyChainDAO.get_orders(order_ids)

        if len(orders) != len(order_ids):
            raise OrderNotFoundException(
                "One or more requested orders"
            )

        has_fragile_order = any(
            bool(order.is_fragile)
            for order in orders
        )

        if has_fragile_order and not bool(carrier.fragile_certified):
            raise BusinessRuleException(
                "Fragile orders can only be assigned "
                "to carriers certified for fragile goods."
            )

        result = SupplyChainDAO.create_shipment(
            shipment,
            order_ids
        )

        if result is None:
            raise CarrierNotFoundException(
                shipment.get_carrier_id()
            )

        MongoLogDAO.log_activity(
            "CREATE_SHIPMENT",
            {
                "shipment_id": result.get_shipment_id(),
                "tracking_number": result.get_tracking_number(),
                "carrier_id": result.get_carrier_id(),
                "order_ids": order_ids
            }
        )

        return result


class ScanEventService(IScanEventService):
    """Handles shipment scans and shipment status transitions."""

    STATUS_SEQUENCE = [
        "Created",
        "InTransit",
        "OutForDelivery",
        "Delivered"
    ]

    STATUS_ALIASES = {
        "In Transit": "InTransit",
        "Picked Up": "InTransit",
        "Out For Delivery": "OutForDelivery"
    }

    @classmethod
    def normalize_status(cls, status):
        return cls.STATUS_ALIASES.get(status, status)

    @classmethod
    def validate_transition(cls, current_status, new_status):
        current_status = cls.normalize_status(current_status)
        new_status = cls.normalize_status(new_status)

        if current_status == "Delivered":
            raise BusinessRuleException(
                "A delivered shipment cannot be modified."
            )

        if current_status == "Delayed":
            raise BusinessRuleException(
                "A delayed shipment must be reviewed "
                "before its tracking status is changed."
            )

        if current_status not in cls.STATUS_SEQUENCE:
            raise BusinessRuleException(
                f"Unknown current shipment status: {current_status}"
            )

        if new_status not in cls.STATUS_SEQUENCE:
            raise BusinessRuleException(
                f"Invalid shipment status: {new_status}"
            )

        current_index = cls.STATUS_SEQUENCE.index(current_status)
        new_index = cls.STATUS_SEQUENCE.index(new_status)

        if new_index != current_index + 1:
            raise BusinessRuleException(
                "Scan events must follow this sequence: "
                "Created -> InTransit -> OutForDelivery -> Delivered."
            )

        return new_status

    def record_scan(self, scan_event):
        SupplyChainDAO.open_overdue_exceptions()

        shipment = SupplyChainDAO.get_shipment(
            scan_event.shipment_id
        )

        if shipment is None:
            raise ShipmentNotFoundException(
                scan_event.shipment_id
            )

        new_status = self.validate_transition(
            shipment.shipment_status,
            scan_event.scan_status
        )

        scan_event.scan_status = new_status

        result = SupplyChainDAO.record_scan(scan_event)

        MongoLogDAO.log_activity(
            "SHIPMENT_SCAN",
            {
                "shipment_id": scan_event.shipment_id,
                "hub_id": scan_event.hub_id,
                "scan_status": new_status
            }
        )

        return result

    def update_shipment_status(self, shipment_id, shipment_status):
        shipment = SupplyChainDAO.get_shipment(shipment_id)

        if shipment is None:
            raise ShipmentNotFoundException(shipment_id)

        new_status = self.validate_transition(
            shipment.shipment_status,
            shipment_status
        )

        updated = SupplyChainDAO.update_shipment_status(
            shipment_id,
            new_status
        )

        if updated:
            MongoLogDAO.log_activity(
                "UPDATE_SHIPMENT_STATUS",
                {
                    "shipment_id": shipment_id,
                    "shipment_status": new_status
                }
            )

        return updated


class FreightService(IFreightService):
    """Calculates freight using configurable weight slabs."""

    def __init__(self, slabs=None):
        self.slabs = slabs if slabs is not None else []

    @classmethod
    def from_config(cls):
        """Load freight slabs from config.ini."""

        try:
            slab_config = DBPropertyUtil.get_property(
                "FREIGHT",
                "slabs"
            )

            slabs = []

            for item in slab_config.split(","):
                maximum_weight, charge = item.split(":")

                slabs.append((
                    Decimal(maximum_weight.strip()),
                    Decimal(charge.strip())
                ))

            return cls(slabs)

        except (ValueError, InvalidOperation, KeyError) as error:
            raise BusinessRuleException(
                f"Invalid freight configuration: {error}"
            )

    def calculate_freight_charge(self, weight: Decimal) -> Decimal:
        try:
            weight = Decimal(str(weight))

        except (InvalidOperation, TypeError, ValueError):
            raise BusinessRuleException(
                "Invalid shipment weight."
            )

        if not weight.is_finite() or weight <= 0:
            raise BusinessRuleException(
                "Weight must be greater than zero."
            )

        if not self.slabs:
            raise BusinessRuleException(
                "Freight slabs have not been configured."
            )

        try:
            sorted_slabs = sorted(
                self.slabs,
                key=lambda slab: Decimal(str(slab[0]))
            )

            previous_limit = Decimal("0")

            for maximum_weight, charge in sorted_slabs:
                maximum_weight = Decimal(str(maximum_weight))
                charge = Decimal(str(charge))

                if (
                    not maximum_weight.is_finite()
                    or not charge.is_finite()
                    or maximum_weight <= previous_limit
                    or charge < 0
                ):
                    raise BusinessRuleException(
                        "Invalid freight slab configuration."
                    )

                previous_limit = maximum_weight

                if weight <= maximum_weight:
                    return charge

        except (InvalidOperation, TypeError, ValueError):
            raise BusinessRuleException(
                "Invalid freight slab configuration."
            )

        raise BusinessRuleException(
            "No freight slab is configured for this weight."
        )


class ExceptionService(IExceptionService):
    """Handles shipment exception creation and resolution."""

    def open_exception(self, exception_case):
        result = SupplyChainDAO.open_exception(exception_case)

        MongoLogDAO.log_activity(
            "OPEN_EXCEPTION",
            {
                "exception_id": result.get_exception_id(),
                "shipment_id": result.get_shipment_id(),
                "exception_type": result.get_exception_type()
            }
        )

        return result

    def resolve_exception(self, exception_id):
        updated = SupplyChainDAO.resolve_exception(exception_id)

        if not updated:
            raise ExceptionCaseNotFoundException(exception_id)

        MongoLogDAO.log_activity(
            "RESOLVE_EXCEPTION",
            {
                "exception_id": exception_id
            }
        )

        return True
