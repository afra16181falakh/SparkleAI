class DomainError(Exception):
    """Base class for errors raised by the service layer, mapped to HTTP
    responses by the handlers registered in app.main."""

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)


class NotFoundError(DomainError):
    pass


class ConflictError(DomainError):
    pass


class PermissionDeniedError(DomainError):
    pass


class InvalidCredentialsError(DomainError):
    pass


class UnprocessableEntityError(DomainError):
    pass
