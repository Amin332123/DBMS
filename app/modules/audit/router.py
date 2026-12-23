from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import Page, PageParams
from app.modules.audit.repository import AuditRepository
from app.modules.audit.schemas import AuditLogOut
from app.modules.audit.service import AuditService
from app.modules.audit.service_impl import AuditServiceImpl
from app.modules.dependencies.authentication import require_roles
from app.modules.users.models import RoleNom

router = APIRouter(prefix="/audit-logs", tags=["audit"])


def get_audit_service(db: Session = Depends(get_db)) -> AuditService:
    return AuditServiceImpl(AuditRepository(db))


@router.get(
    "",
    response_model=Page[AuditLogOut],
    dependencies=[Depends(require_roles(RoleNom.ADMIN))],
)
def list_audit_logs(
    params: PageParams = Depends(),
    entite: str | None = Query(default=None),
    service: AuditService = Depends(get_audit_service),
) -> Page[AuditLogOut]:
    return service.list_logs(params, entite)
