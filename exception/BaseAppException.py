
class BaseAppException(Exception):
    """Base exception for the Supply Chain application."""

    def __init__(self, message="An application error occurred"):
        self.message = message
        super().__init__(self.message)
