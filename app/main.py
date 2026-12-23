from fastapi import FastAPI

from app.core.config import settings
from fastapi import HTTPException
from fastapi.exceptions import RequestValidationError

from app.core.exceptions import (
    DBMSException,
    dbms_exception_handler,
    http_exception_handler,
    unhandled_exception_handler,
    validation_exception_handler,
)
from app.core.logging import setup_logging
from app.modules.affectations.router import router as affectations_router
from app.modules.audit.router import router as audit_router
from app.modules.comptes.router import router as comptes_router
from app.modules.transactions.router import router as transactions_router
from app.modules.users.router import router as users_router
from app.modules.auth.router import router as auth_router
setup_logging()

app = FastAPI(
    title=settings.app_name,
    description="REST API for users, assignments, accounts, transactions, and audit history.",
    version="1.0.0",
)
app.add_exception_handler(DBMSException, dbms_exception_handler)
app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(HTTPException, http_exception_handler)
app.add_exception_handler(Exception, unhandled_exception_handler)

app.include_router(auth_router)
app.include_router(users_router)
app.include_router(affectations_router)
app.include_router(comptes_router)
app.include_router(transactions_router)
app.include_router(audit_router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}




