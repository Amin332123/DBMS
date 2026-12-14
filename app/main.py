from fastapi import FastAPI

from app.core.config import settings

from app.core.exceptions import (

    DBMSException,

    dbms_exception_handler,

    unhandled_exception_handler,

)

from app.core.logging import setup_logging



setup_logging()



app = FastAPI(title=settings.app_name)

app.add_exception_handler(DBMSException, dbms_exception_handler)

app.add_exception_handler(Exception, unhandled_exception_handler)



@app.get("/health", tags=["system"])

def health():

    return {"status": "ok"}
