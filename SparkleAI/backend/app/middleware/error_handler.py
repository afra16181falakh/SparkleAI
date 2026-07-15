from fastapi import FastAPI, Request, status
from fastapi.responses import JSONResponse

from app.core.exceptions import (
    ConflictError,
    InvalidCredentialsError,
    NotFoundError,
    PermissionDeniedError,
    UnprocessableEntityError,
)

_STATUS_MAP = {
    NotFoundError: status.HTTP_404_NOT_FOUND,
    ConflictError: status.HTTP_409_CONFLICT,
    PermissionDeniedError: status.HTTP_403_FORBIDDEN,
    InvalidCredentialsError: status.HTTP_401_UNAUTHORIZED,
    UnprocessableEntityError: status.HTTP_422_UNPROCESSABLE_ENTITY,
}


def _error_envelope(code: str, message: str) -> dict:
    return {"error": {"code": code, "message": message}}


def register_exception_handlers(app: FastAPI) -> None:
    for exc_cls, http_status in _STATUS_MAP.items():

        def _make_handler(status_code: int):
            async def _handler(request: Request, exc: Exception) -> JSONResponse:
                return JSONResponse(
                    status_code=status_code,
                    content=_error_envelope(exc.__class__.__name__, str(exc)),
                )

            return _handler

        app.add_exception_handler(exc_cls, _make_handler(http_status))
