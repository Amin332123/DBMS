from app.core.pagination import Page, PageParams
from app.modules.audit.mapper import audit_to_out
from app.modules.audit.models import AuditLog
from app.modules.audit.repository import AuditRepository
from app.modules.audit.schemas import AuditLogOut
from app.modules.audit.service import AuditService


class AuditServiceImpl(AuditService):
    def __init__(self, repository: AuditRepository):
        self.repository = repository

    def record(
        self,
        *,
        performed_by: int,
        action: str,
        entite: str,
        identite: int,
        details: str | None = None,
    ) -> None:
        self.repository.add(
            AuditLog(
                iduser=performed_by,
                action=action,
                entite=entite,
                identite=identite,
                details=details,
            )
        )

    def list_logs(
        self, params: PageParams, entite: str | None = None
    ) -> Page[AuditLogOut]:
        logs, total = self.repository.list_logs(
            offset=params.offset, limit=params.size, entite=entite
        )
        return Page(
            items=[audit_to_out(log) for log in logs],
            total=total,
            page=params.page,
            size=params.size,
        )
