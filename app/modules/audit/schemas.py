from datetime import datetime

from pydantic import BaseModel, ConfigDict


class AuditLogOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    iduser: int
    action: str
    entite: str
    identite: int
    details: str | None
    date: datetime