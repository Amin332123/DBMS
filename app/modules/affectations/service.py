from abc import ABC, abstractmethod

from app.core.pagination import Page, PageParams
from app.modules.affectations.schemas import AffectationCreate, AffectationOut


class AffectationService(ABC):
    @abstractmethod
    def assign(self, data: AffectationCreate) -> AffectationOut:
        raise NotImplementedError

    @abstractmethod
    def list_assignments(
        self, params: PageParams, manager_id: int | None = None
    ) -> Page[AffectationOut]:
        raise NotImplementedError

    @abstractmethod
    def is_assigned(self, manager_id: int, client_id: int) -> bool:
        raise NotImplementedError

    @abstractmethod
    def get_client_ids(self, manager_id: int) -> list[int]:
        raise NotImplementedError