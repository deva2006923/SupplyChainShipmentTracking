
import time

from service.OverdueExceptionScheduler import (
    OverdueExceptionScheduler
)


def main():
    scheduler = OverdueExceptionScheduler(
        interval_seconds=3600
    )

    scheduler.start()

    try:
        while True:
            time.sleep(1)

    except KeyboardInterrupt:
        print("\nStopping overdue exception scheduler...")
        scheduler.stop()


if __name__ == "__main__":
    main()
