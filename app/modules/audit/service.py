from abc import ABC, abstractmethod

from app.core.pagination import Page, PageParams
from app.modules.audit.schemas import AuditLogOut


class AuditService(ABC):
    @abstractmethod
    def record(
        self,
        *,
        performed_by: int,
        action: str,
        entite: str,
        identite: int,
        details: str | None = None,
    ) -> None:
        raise NotImplementedError

    @abstractmethod
    def list_logs(
        self, params: PageParams, entite: str | None = None
    ) -> Page[AuditLogOut]:
        raise NotImplementedError