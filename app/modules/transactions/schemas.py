from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, Field

from app.modules.transactions.models import TypeTransaction


class DepositRequest(BaseModel):
    account_id: int
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    motif: str | None = Field(default=None, max_length=255)


class WithdrawalRequest(BaseModel):
    account_id: int
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    motif: str | None = Field(default=None, max_length=255)


class TransferRequest(BaseModel):
    source_account_id: int
    destination_account_id: int
    amount: Decimal = Field(gt=0, max_digits=12, decimal_places=2)
    motif: str | None = Field(default=None, max_length=255)


class TransactionOut(BaseModel):
    id: int
    type: TypeTransaction
    montant: Decimal
    date: datetime
    motif: str | None
    idcompte: int | None = None
    idcomptesource: int | None = None
    idcompte_destination: int | None = None