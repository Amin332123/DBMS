from abc import ABC, abstractmethod
from datetime import datetime
from decimal import Decimal

from app.core.pagination import Page, PageParams
from app.modules.transactions.models import TypeTransaction
from app.modules.transactions.schemas import (
    DepositRequest,
    TransactionOut,
    TransferRequest,
    WithdrawalRequest,
)


class TransactionService(ABC):
    @abstractmethod
    def deposit(self, data: DepositRequest, current_user) -> TransactionOut:
        raise NotImplementedError

    @abstractmethod
    def withdraw(self, data: WithdrawalRequest, current_user) -> TransactionOut:
        raise NotImplementedError

    @abstractmethod
    def transfer(self, data: TransferRequest, current_user) -> TransactionOut:
        raise NotImplementedError

    @abstractmethod
    def list_transactions(
        self,
        params: PageParams,
        account_ids: list[int] | None,
        transaction_type: TypeTransaction | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        min_amount: Decimal | None = None,
        max_amount: Decimal | None = None,
    ) -> Page[TransactionOut]:
        raise NotImplementedError
