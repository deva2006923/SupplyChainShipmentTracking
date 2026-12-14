
import logging
import threading
import time

from dao.SupplyChainDAO import SupplyChainDAO


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


class OverdueExceptionScheduler:
    """Automatically checks for overdue shipments at fixed intervals."""

    def __init__(self, interval_seconds=3600):
        if interval_seconds <= 0:
            raise ValueError("Interval must be greater than zero.")

        self.interval_seconds = interval_seconds
        self.stop_event = threading.Event()
        self.thread = None

    def check_overdue_shipments(self):
        try:
            count = SupplyChainDAO.open_overdue_exceptions()

            logging.info(
                "Overdue shipment check completed. "
                "New exceptions created: %s",
                count
            )

        except Exception:
            logging.exception(
                "Failed to check overdue shipments."
            )

    def _run(self):
        while not self.stop_event.is_set():
            self.check_overdue_shipments()

            if self.stop_event.wait(self.interval_seconds):
                break

    def start(self):
        if self.thread is not None and self.thread.is_alive():
            logging.warning("Scheduler is already running.")
            return

        self.stop_event.clear()

        self.thread = threading.Thread(
            target=self._run,
            name="OverdueExceptionScheduler",
            daemon=True
        )

        self.thread.start()

        logging.info(
            "Overdue exception scheduler started. "
            "Check interval: %s seconds.",
            self.interval_seconds
        )

    def stop(self):
        self.stop_event.set()

        if self.thread is not None:
            self.thread.join()

        logging.info("Overdue exception scheduler stopped.")
