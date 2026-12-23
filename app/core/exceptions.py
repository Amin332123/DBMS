
import logging
from fastapi import Request
from fastapi.encoders import jsonable_encoder
from fastapi.exceptions import RequestValidationError
from fastapi import HTTPException
from fastapi.responses import JSONResponse

logger = logging.getLogger(__name__)


class DBMSException(Exception):
    status_code = 400
    code = "BUSINESS_ERROR"

    def __init__(self, message: str):
        self.message = message
        super().__init__(message)

class NotFoundException(DBMSException):
    status_code = 404
    code = "NOT_FOUND"

class ConflictException(DBMSException):
    status_code = 409
    code = "CONFLICT"

class ForbiddenException(DBMSException):
    status_code = 403
    code = "FORBIDDEN"

class BusinessRuleException(DBMSException):
    status_code = 422
    code = "BUSINESS_RULE_VIOLATION"

async def dbms_exception_handler(_request: Request, exc: DBMSException):
    logger.warning("%s: %s", exc.code, exc.message)
    return JSONResponse(
        status_code=exc.status_code,
        content={"error": {"code": exc.code, "message": exc.message}},
    )

async def unhandled_exception_handler(request: Request, _exc: Exception):
    logger.exception("Unhandled error while processing %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=500,
        content={"error": {"code": "INTERNAL_ERROR", "message": "Internal server error"}},
    )


async def validation_exception_handler(
    request: Request, exc: RequestValidationError
):
    logger.info("Invalid request for %s %s", request.method, request.url.path)
    return JSONResponse(
        status_code=422,
        content={
            "error": {
                "code": "VALIDATION_ERROR",
                "message": "Request validation failed",
                "details": jsonable_encoder(exc.errors()),
            }
        },
    )


async def http_exception_handler(_request: Request, exc: HTTPException):
    return JSONResponse(
        status_code=exc.status_code,
        content={
            "error": {
                "code": "HTTP_ERROR",
                "message": str(exc.detail),
            }
        },
        headers=exc.headers,
    )