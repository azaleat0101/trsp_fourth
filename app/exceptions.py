class CustomExceptionA(Exception):
    def __init__(self, message: str = "Custom Exception A occurred"):
        self.message = message
        self.status_code = 400


class CustomExceptionB(Exception):
    def __init__(self, message: str = "Custom Exception B occurred"):
        self.message = message
        self.status_code = 404