from datetime import date
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field

from app.modules.comptes.models import StatutCompte, TypeCompte


class CompteCreate(BaseModel):
    iduser: int
    typecompte: TypeCompte


class CompteStatusUpdate(BaseModel):
    statut: StatutCompte


class CompteOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    numerocompte: str
    solde: Decimal = Field(decimal_places=2)
    typecompte: TypeCompte
    statut: StatutCompte
    dateouverture: date
    iduser: int