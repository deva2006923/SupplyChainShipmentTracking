
from datetime import datetime
from decimal import Decimal, InvalidOperation

from entity.Customer import Customer
from entity.CustomerOrder import CustomerOrder
from entity.Carrier import Carrier
from entity.Shipment import Shipment
from entity.ScanEvent import ScanEvent
from entity.ExceptionCase import ExceptionCase

from service.ServiceImplementations import (
    CustomerOrderService,
    ShipmentService,
    ScanEventService,
    FreightService,
    ExceptionService
)


class MainMenu:

    def __init__(self):
        self.customer_order_service = CustomerOrderService()
        self.shipment_service = ShipmentService()
        self.scan_event_service = ScanEventService()
        self.freight_service = FreightService.from_config()
        self.exception_service = ExceptionService()

    def display_menu(self):
        print("\n" + "=" * 55)
        print("       SUPPLY CHAIN SHIPMENT TRACKING SYSTEM")
        print("=" * 55)
        print("1. Create Customer")
        print("2. Create Customer Order")
        print("3. Register Carrier")
        print("4. Create Shipment")
        print("5. Record Shipment Scan")
        print("6. Update Shipment Status")
        print("7. Calculate Freight Charge")
        print("8. Open Shipment Exception")
        print("9. Resolve Shipment Exception")
        print("0. Exit")
        print("=" * 55)

    @staticmethod
    def read_integer(message):
        return int(input(message).strip())

    @staticmethod
    def read_decimal(message):
        return Decimal(input(message).strip())

    @staticmethod
    def read_datetime(message):
        value = input(message).strip()
        return datetime.strptime(value, "%Y-%m-%d %H:%M:%S")

    @staticmethod
    def read_boolean(message):
        value = input(message + " (yes/no): ").strip().lower()

        if value in ("yes", "y"):
            return True

        if value in ("no", "n"):
            return False

        raise ValueError("Please enter yes or no.")

    def create_customer(self):
        print("\n--- CREATE CUSTOMER ---")

        customer = Customer(
            None,
            input("Customer Name: ").strip(),
            input("Email: ").strip(),
            input("Phone: ").strip(),
            input("Address: ").strip()
        )

        result = self.customer_order_service.create_customer(customer)

        print("\nCustomer created successfully!")
        print("Customer ID:", result.get_customer_id())

    def create_order(self):
        print("\n--- CREATE CUSTOMER ORDER ---")

        order = CustomerOrder(
            None,
            self.read_integer("Customer ID: "),
            self.read_datetime("Order Date (YYYY-MM-DD HH:MM:SS): "),
            self.read_decimal("Order Weight (kg): "),
            self.read_boolean("Is the order fragile?")
        )

        result = self.customer_order_service.create_order(order)

        print("\nOrder created successfully!")
        print("Order ID:", result.get_order_id())

    def register_carrier(self):
        print("\n--- REGISTER CARRIER ---")

        carrier = Carrier(
            None,
            input("Carrier Name: ").strip(),
            input("Contact Number: ").strip(),
            input("Email: ").strip(),
            self.read_boolean("Is the carrier certified for fragile goods?")
        )

        result = self.shipment_service.create_carrier(carrier)

        print("\nCarrier registered successfully!")
        print("Carrier ID:", result.get_carrier_id())

    def create_shipment(self):
        print("\n--- CREATE SHIPMENT ---")

        carrier_id = self.read_integer("Carrier ID: ")
        origin_hub_id = self.read_integer("Origin Hub ID: ")
        destination_hub_id = self.read_integer("Destination Hub ID: ")

        tracking_number = input("Tracking Number: ").strip()

        shipment_date = self.read_datetime(
            "Shipment Date (YYYY-MM-DD HH:MM:SS): "
        )

        expected_delivery_date = self.read_datetime(
            "Expected Delivery Date (YYYY-MM-DD HH:MM:SS): "
        )

        order_ids_input = input(
            "Enter Order IDs separated by commas: "
        )

        order_ids = [
            int(value.strip())
            for value in order_ids_input.split(",")
            if value.strip()
        ]

        shipment = Shipment(
            None,
            carrier_id,
            origin_hub_id,
            destination_hub_id,
            tracking_number,
            shipment_date,
            expected_delivery_date,
            None,
            "Created"
        )

        result = self.shipment_service.create_shipment(
            shipment,
            order_ids
        )

        print("\nShipment created successfully!")
        print("Shipment ID:", result.get_shipment_id())
        print("Tracking Number:", result.get_tracking_number())
        print("Status:", result.get_shipment_status())

    def record_shipment_scan(self):
        print("\n--- RECORD SHIPMENT SCAN ---")

        scan_event = ScanEvent(
            None,
            self.read_integer("Shipment ID: "),
            self.read_integer("Hub ID: "),
            self.read_datetime("Scan Time (YYYY-MM-DD HH:MM:SS): "),
            input(
                "Scan Status (InTransit/OutForDelivery/Delivered): "
            ).strip()
        )

        result = self.scan_event_service.record_scan(scan_event)

        print("\nShipment scan recorded successfully!")
        print("Shipment ID:", result.shipment_id)
        print("Updated Status:", result.scan_status)

    def update_shipment_status(self):
        print("\n--- UPDATE SHIPMENT STATUS ---")

        shipment_id = self.read_integer("Shipment ID: ")

        status = input(
            "New Status (InTransit/OutForDelivery/Delivered): "
        ).strip()

        updated = self.scan_event_service.update_shipment_status(
            shipment_id,
            status
        )

        if updated:
            print("\nShipment status updated successfully!")
        else:
            print("\nShipment status was not updated.")

    def calculate_freight(self):
        print("\n--- CALCULATE FREIGHT CHARGE ---")

        weight = self.read_decimal("Enter shipment weight (kg): ")

        charge = self.freight_service.calculate_freight_charge(weight)

        print("\nFreight calculation completed!")
        print("Weight:", weight, "kg")
        print("Freight Charge:", charge)

    def open_shipment_exception(self):
        print("\n--- OPEN SHIPMENT EXCEPTION ---")

        exception_case = ExceptionCase(
            None,
            self.read_integer("Shipment ID: "),
            input("Exception Type: ").strip(),
            input("Exception Description: ").strip(),
            datetime.now(),
            None
        )

        result = self.exception_service.open_exception(exception_case)

        print("\nException opened successfully!")
        print("Exception ID:", result.get_exception_id())

    def resolve_shipment_exception(self):
        print("\n--- RESOLVE SHIPMENT EXCEPTION ---")

        exception_id = self.read_integer("Exception ID: ")

        result = self.exception_service.resolve_exception(exception_id)

        if result:
            print("\nException resolved successfully!")

    def run(self):
        while True:
            self.display_menu()

            try:
                choice = input("Enter your choice: ").strip()

                if choice == "1":
                    self.create_customer()

                elif choice == "2":
                    self.create_order()

                elif choice == "3":
                    self.register_carrier()

                elif choice == "4":
                    self.create_shipment()

                elif choice == "5":
                    self.record_shipment_scan()

                elif choice == "6":
                    self.update_shipment_status()

                elif choice == "7":
                    self.calculate_freight()

                elif choice == "8":
                    self.open_shipment_exception()

                elif choice == "9":
                    self.resolve_shipment_exception()

                elif choice == "0":
                    print("\nThank you for using the Supply Chain System!")
                    break

                else:
                    print("\nInvalid menu choice. Please select 0-9.")

            except (ValueError, InvalidOperation) as error:
                print("\nInvalid input:", error)

            except Exception as error:
                print("\nOperation failed:", error)

            input("\nPress Enter to return to the main menu...")


if __name__ == "__main__":
    application = MainMenu()
    application.run()
