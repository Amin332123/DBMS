from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import Page, PageParams
from app.modules.audit.repository import AuditRepository
from app.modules.audit.service_impl import AuditServiceImpl
from app.modules.comptes.models import StatutCompte, TypeCompte
from app.modules.comptes.repository import CompteRepository
from app.modules.comptes.schemas import CompteCreate, CompteOut, CompteStatusUpdate
from app.modules.comptes.service import CompteService
from app.modules.comptes.service_impl import CompteServiceImpl
from app.modules.users.repository import UserRepository
from app.modules.users.service_impl import UserServiceImpl

router = APIRouter(prefix="/accounts", tags=["accounts"])


def get_compte_service(db: Session = Depends(get_db)) -> CompteService:
    audit_service = AuditServiceImpl(AuditRepository(db))
    user_service = UserServiceImpl(db, UserRepository(db), audit_service)
    return CompteServiceImpl(
        db, CompteRepository(db), user_service, audit_service
    )


@router.post("", response_model=CompteOut, status_code=201)
def create_account(
    data: CompteCreate,
    service: CompteService = Depends(get_compte_service),
) -> CompteOut:
    return service.create_account(data)


@router.get("", response_model=Page[CompteOut])
def list_accounts(
    params: PageParams = Depends(),
    typecompte: TypeCompte | None = Query(default=None),
    statut: StatutCompte | None = Query(default=None),
    search: str | None = Query(default=None, min_length=1),
    service: CompteService = Depends(get_compte_service),
) -> Page[CompteOut]:
    return service.list_accounts(params, None, typecompte, statut, search)


@router.get("/{account_id}", response_model=CompteOut)
def get_account(
    account_id: int,
    service: CompteService = Depends(get_compte_service),
) -> CompteOut:
    return service.get_account(account_id)


@router.patch("/{account_id}/status", response_model=CompteOut)
def update_account_status(
    account_id: int,
    data: CompteStatusUpdate,
    service: CompteService = Depends(get_compte_service),
) -> CompteOut:
    return service.set_status(account_id, data.statut)
