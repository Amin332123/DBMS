from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import BusinessRuleException
from app.core.pagination import Page, PageParams
from app.modules.affectations.repository import AffectationRepository
from app.modules.affectations.schemas import AffectationCreate, AffectationOut
from app.modules.affectations.service import AffectationService
from app.modules.affectations.service_impl import AffectationServiceImpl
from app.modules.audit.repository import AuditRepository
from app.modules.audit.service_impl import AuditServiceImpl
from app.modules.dependencies.authentication import require_roles
from app.modules.users.models import RoleNom, User
from app.modules.users.repository import UserRepository
from app.modules.users.service_impl import UserServiceImpl

router = APIRouter(prefix="/assignments", tags=["assignments"])


def get_affectation_service(db: Session = Depends(get_db)) -> AffectationService:
    audit_service = AuditServiceImpl(AuditRepository(db))
    user_service = UserServiceImpl(db, UserRepository(db), audit_service)
    return AffectationServiceImpl(
        db, AffectationRepository(db), user_service, audit_service
    )


@router.post(
    "",
    response_model=AffectationOut,
    status_code=201,
    dependencies=[Depends(require_roles(RoleNom.ADMIN))],
)
def assign_client(
    data: AffectationCreate,
    service: AffectationService = Depends(get_affectation_service),
) -> AffectationOut:
    return service.assign(data)


@router.put(
    "/{client_id}",
    response_model=AffectationOut,
    dependencies=[Depends(require_roles(RoleNom.ADMIN))],
)
def reassign_client(
    client_id: int,
    data: AffectationCreate,
    service: AffectationService = Depends(get_affectation_service),
) -> AffectationOut:
    if data.idclient != client_id:
        raise BusinessRuleException("The path client ID must match the request body")
    return service.assign(data)


@router.get("", response_model=Page[AffectationOut])
def list_assignments(
    params: PageParams = Depends(),
    current_user: User = Depends(
        require_roles(RoleNom.ADMIN, RoleNom.GESTIONNAIRE)
    ),
    service: AffectationService = Depends(get_affectation_service),
) -> Page[AffectationOut]:
    manager_id = None
    if current_user.role.nom == RoleNom.GESTIONNAIRE:
        manager_id = current_user.id
    return service.list_assignments(params, manager_id)
