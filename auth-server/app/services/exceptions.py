class EmailAlreadyRegistered(Exception):
    pass

class ClientRegistrationError(Exception):
    pass

class OAuthError(Exception):
    def __init__(
        self,
        error: str,
        description: str,
        status_code: int = 400
    ):
        self.error = error
        self.description = description
        self.status_code = status_code

        super().__init__(description)
        #initializes the parent Exception class so Python handles it like a normal exception.

class ValidateError(Exception):
    pass