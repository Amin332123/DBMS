from datetime import date

from pydantic import BaseModel, ConfigDict


class AffectationCreate(BaseModel):
    idclient: int
    idgestionnaire: int


class AffectationOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    idclient: int
    idgestionnaire: int
    date_affectation: date