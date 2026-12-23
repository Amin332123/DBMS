from datetime import datetime
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import BusinessRuleException
from app.core.pagination import Page, PageParams
from app.modules.affectations.repository import AffectationRepository
from app.modules.audit.repository import AuditRepository
from app.modules.audit.service_impl import AuditServiceImpl
from app.modules.comptes.repository import CompteRepository
from app.modules.comptes.service_impl import CompteServiceImpl
from app.modules.dependencies.authentication import get_current_user, require_roles
from app.modules.transactions.models import TypeTransaction
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.schemas import (
    DepositRequest,
    TransactionOut,
    TransferRequest,
    WithdrawalRequest,
)
from app.modules.transactions.service import TransactionService
from app.modules.transactions.service_impl import TransactionServiceImpl
from app.modules.users.models import RoleNom, User
from app.modules.users.repository import UserRepository
from app.modules.users.service_impl import UserServiceImpl

router = APIRouter(prefix="/transactions", tags=["transactions"])


def get_transaction_service(db: Session = Depends(get_db)) -> TransactionService:
    audit_service = AuditServiceImpl(AuditRepository(db))
    user_service = UserServiceImpl(db, UserRepository(db), audit_service)
    account_service = CompteServiceImpl(
        db, CompteRepository(db), user_service, audit_service
    )
    return TransactionServiceImpl(db, TransactionRepository(db), account_service)


@router.post("/deposits", response_model=TransactionOut, status_code=201)
def create_deposit(
    data: DepositRequest,
    current_user: User = Depends(require_roles(RoleNom.CLIENT)),
    service: TransactionService = Depends(get_transaction_service),
) -> TransactionOut:
    return service.deposit(data, current_user)


@router.post("/withdrawals", response_model=TransactionOut, status_code=201)
def create_withdrawal(
    data: WithdrawalRequest,
    current_user: User = Depends(require_roles(RoleNom.CLIENT)),
    service: TransactionService = Depends(get_transaction_service),
) -> TransactionOut:
    return service.withdraw(data, current_user)


@router.post("/transfers", response_model=TransactionOut, status_code=201)
def create_transfer(
    data: TransferRequest,
    current_user: User = Depends(require_roles(RoleNom.CLIENT)),
    service: TransactionService = Depends(get_transaction_service),
) -> TransactionOut:
    return service.transfer(data, current_user)


@router.get("", response_model=Page[TransactionOut])
def list_transactions(
    params: PageParams = Depends(),
    type: TypeTransaction | None = Query(default=None),
    date_from: datetime | None = Query(default=None),
    date_to: datetime | None = Query(default=None),
    min_amount: Decimal | None = Query(default=None, gt=0),
    max_amount: Decimal | None = Query(default=None, gt=0),
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
    service: TransactionService = Depends(get_transaction_service),
) -> Page[TransactionOut]:
    if date_from is not None and date_to is not None and date_from > date_to:
        raise BusinessRuleException("date_from must be before or equal to date_to")
    if min_amount is not None and max_amount is not None and min_amount > max_amount:
        raise BusinessRuleException("min_amount must be less than or equal to max_amount")

    account_ids = None
    if current_user.role.nom == RoleNom.CLIENT:
        account_ids = CompteRepository(db).get_account_ids([current_user.id])
    if current_user.role.nom == RoleNom.GESTIONNAIRE:
        client_ids = AffectationRepository(db).get_client_ids(current_user.id)
        account_ids = CompteRepository(db).get_account_ids(client_ids)

    return service.list_transactions(
        params=params,
        account_ids=account_ids,
        transaction_type=type,
        date_from=date_from,
        date_to=date_to,
        min_amount=min_amount,
        max_amount=max_amount,
    )
