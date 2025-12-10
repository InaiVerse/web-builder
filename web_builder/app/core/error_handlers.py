from fastapi import Request, status, HTTPException
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy.exc import IntegrityError, SQLAlchemyError

from .response import error_response
from .exceptions import AppException


def register_exception_handlers(app):

    # -------------------------------
    # App Custom Exceptions
    # -------------------------------
    @app.exception_handler(AppException)
    async def app_exception_handler(request: Request, exc: AppException):
        return error_response(
            error=exc.message,
            code=exc.code,
            status_code=exc.status_code,
            details=exc.details
        )

    # -------------------------------
    # Validation Errors (Pydantic)
    # -------------------------------
    @app.exception_handler(RequestValidationError)
    async def validation_exception_handler(request: Request, exc: RequestValidationError):

        clean_details = []

        for err in exc.errors():
            msg = err.get("msg")
            ctx = err.get("ctx")

            # Convert "msg" if it is an exception object
            if isinstance(msg, Exception):
                msg = str(msg)

            # Convert ctx.error (ValueError object) to string
            if ctx and "error" in ctx and isinstance(ctx["error"], Exception):
                ctx["error"] = str(ctx["error"])

            clean_details.append({
                "loc": err.get("loc"),
                "msg": msg,
                "type": err.get("type"),
                "ctx": ctx,
            })

        return error_response(
            error="Validation error",
            code="VALIDATION_ERROR",
            status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
            details=clean_details
        )

    # -------------------------------
    # Integrity Errors (Unique fields)
    # -------------------------------
    @app.exception_handler(IntegrityError)
    async def sqlalchemy_integrity_error(request: Request, exc: IntegrityError):
        return error_response(
            error="Database integrity error",
            code="DB_INTEGRITY_ERROR",
            status_code=status.HTTP_400_BAD_REQUEST,
            details=str(exc.orig) if exc.orig else None
        )

    # -------------------------------
    # HTTPExceptions (raise HTTPException())
    # -------------------------------
    @app.exception_handler(HTTPException)
    async def http_exception_handler(request: Request, exc: HTTPException):
        return error_response(
            error=exc.detail,
            code=getattr(exc, "code", "HTTP_ERROR"),
            status_code=exc.status_code,
            details=getattr(exc, "details", None)
        )

    # -------------------------------
    # SQLAlchemy Base Errors
    # -------------------------------
    @app.exception_handler(SQLAlchemyError)
    async def sqlalchemy_error_handler(request: Request, exc: SQLAlchemyError):
        return error_response(
            error="Database error occurred",
            code="DATABASE_ERROR",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=str(exc)
        )

    # -------------------------------
    # All Other Unhandled Exceptions
    # -------------------------------
    @app.exception_handler(Exception)
    async def generic_exception_handler(request: Request, exc: Exception):
        return error_response(
            error="An unexpected error occurred",
            code="INTERNAL_SERVER_ERROR",
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            details=str(exc)
        )
