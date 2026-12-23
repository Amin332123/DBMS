from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import ForbiddenException
from app.core.pagination import Page, PageParams
from app.modules.affectations.repository import AffectationRepository
from app.modules.audit.repository import AuditRepository
from app.modules.audit.service_impl import AuditServiceImpl
from app.modules.comptes.models import StatutCompte, TypeCompte
from app.modules.comptes.repository import CompteRepository
from app.modules.comptes.schemas import CompteCreate, CompteOut, CompteStatusUpdate
from app.modules.comptes.service import CompteService
from app.modules.comptes.service_impl import CompteServiceImpl
from app.modules.dependencies.authentication import get_current_user, require_roles
from app.modules.users.models import RoleNom, User
from app.modules.users.repository import UserRepository
from app.modules.users.service_impl import UserServiceImpl

router = APIRouter(prefix="/accounts", tags=["accounts"])


def get_compte_service(db: Session = Depends(get_db)) -> CompteService:
    audit_service = AuditServiceImpl(AuditRepository(db))
    user_service = UserServiceImpl(db, UserRepository(db), audit_service)
    return CompteServiceImpl(
        db, CompteRepository(db), user_service, audit_service
    )


def check_account_access(db: Session, current_user: User, account: CompteOut):
    if current_user.role.nom == RoleNom.ADMIN:
        return
    if current_user.role.nom == RoleNom.CLIENT:
        if account.iduser != current_user.id:
            raise ForbiddenException("This account is not yours")
    if current_user.role.nom == RoleNom.GESTIONNAIRE:
        if not AffectationRepository(db).is_assigned(current_user.id, account.iduser):
            raise ForbiddenException("This client is not assigned to you")


@router.post("", response_model=CompteOut, status_code=201)
def create_account(
    data: CompteCreate,
    current_user: User = Depends(require_roles(RoleNom.GESTIONNAIRE)),
    db: Session = Depends(get_db),
    service: CompteService = Depends(get_compte_service),
) -> CompteOut:
    if not AffectationRepository(db).is_assigned(current_user.id, data.iduser):
        raise ForbiddenException("This client is not assigned to you")
    return service.create_account(data)


@router.get("", response_model=Page[CompteOut])
def list_accounts(
    params: PageParams = Depends(),
    typecompte: TypeCompte | None = Query(default=None),
    statut: StatutCompte | None = Query(default=None),
    search: str | None = Query(default=None, min_length=1),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    service: CompteService = Depends(get_compte_service),
) -> Page[CompteOut]:
    user_ids = None
    if current_user.role.nom == RoleNom.CLIENT:
        user_ids = [current_user.id]
    if current_user.role.nom == RoleNom.GESTIONNAIRE:
        user_ids = AffectationRepository(db).get_client_ids(current_user.id)
    return service.list_accounts(params, user_ids, typecompte, statut, search)


@router.get("/{account_id}", response_model=CompteOut)
def get_account(
    account_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    service: CompteService = Depends(get_compte_service),
) -> CompteOut:
    account = service.get_account(account_id)
    check_account_access(db, current_user, account)
    return account


@router.patch("/{account_id}/status", response_model=CompteOut)
def update_account_status(
    account_id: int,
    data: CompteStatusUpdate,
    current_user: User = Depends(require_roles(RoleNom.GESTIONNAIRE)),
    db: Session = Depends(get_db),
    service: CompteService = Depends(get_compte_service),
) -> CompteOut:
    account = service.get_account(account_id)
    check_account_access(db, current_user, account)
    return service.set_status(account_id, data.statut)
