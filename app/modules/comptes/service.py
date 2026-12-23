from abc import ABC, abstractmethod
from decimal import Decimal

from app.core.pagination import Page, PageParams
from app.modules.comptes.models import StatutCompte, TypeCompte
from app.modules.comptes.schemas import CompteCreate, CompteOut


class CompteService(ABC):
    @abstractmethod
    def create_account(self, data: CompteCreate) -> CompteOut:
        raise NotImplementedError

    @abstractmethod
    def get_account(self, account_id: int) -> CompteOut:
        raise NotImplementedError

    @abstractmethod
    def get_account_for_update(self, account_id: int) -> CompteOut:
        raise NotImplementedError

    @abstractmethod
    def adjust_balance(self, account_id: int, amount: Decimal) -> None:
        raise NotImplementedError

    @abstractmethod
    def get_account_ids(self, user_ids: list[int]) -> list[int]:
        raise NotImplementedError

    @abstractmethod
    def list_accounts(
        self,
        params: PageParams,
        user_ids: list[int] | None,
        account_type: TypeCompte | None = None,
        status: StatutCompte | None = None,
        search: str | None = None,
    ) -> Page[CompteOut]:
        raise NotImplementedError

    @abstractmethod
    def set_status(
        self, account_id: int, status: StatutCompte
    ) -> CompteOut:
        raise NotImplementedError