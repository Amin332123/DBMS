from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.pagination import Page, PageParams
from app.modules.audit.repository import AuditRepository
from app.modules.audit.service_impl import AuditServiceImpl
from app.modules.users.models import RoleNom, StatutUtilisateur
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import UserCreate, UserOut, UserStatusUpdate, UserUpdate
from app.modules.users.service import UserService
from app.modules.users.service_impl import UserServiceImpl

router = APIRouter(prefix="/users", tags=["users"])


def get_user_service(db: Session = Depends(get_db)) -> UserService:
    audit_service = AuditServiceImpl(AuditRepository(db))
    return UserServiceImpl(db, UserRepository(db), audit_service)


@router.post("", response_model=UserOut, status_code=201)
def create_user(
    data: UserCreate,
    service: UserService = Depends(get_user_service),
) -> UserOut:
    return service.create_user(data)


@router.get("", response_model=Page[UserOut])
def list_users(
    params: PageParams = Depends(),
    search: str | None = Query(default=None, min_length=1),
    role: RoleNom | None = Query(default=None),
    statut: StatutUtilisateur | None = Query(default=None),
    service: UserService = Depends(get_user_service),
) -> Page[UserOut]:
    return service.list_users(params, search, role, statut)


@router.get("/{user_id}", response_model=UserOut)
def get_user(
    user_id: int,
    service: UserService = Depends(get_user_service),
) -> UserOut:
    return service.get_user(user_id)


@router.patch("/{user_id}", response_model=UserOut)
def update_user(
    user_id: int,
    data: UserUpdate,
    service: UserService = Depends(get_user_service),
) -> UserOut:
    return service.update_user(user_id, data)


@router.patch("/{user_id}/status", response_model=UserOut)
def update_user_status(
    user_id: int,
    data: UserStatusUpdate,
    service: UserService = Depends(get_user_service),
) -> UserOut:
    return service.set_statut(user_id, data.statut)
