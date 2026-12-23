from decimal import Decimal

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException, NotFoundException
from app.core.pagination import Page, PageParams
from app.modules.audit.service import AuditService
from app.modules.comptes.mapper import compte_to_out
from app.modules.comptes.models import Compte, StatutCompte, TypeCompte
from app.modules.comptes.repository import CompteRepository
from app.modules.comptes.schemas import CompteCreate, CompteOut
from app.modules.comptes.service import CompteService
from app.modules.users.models import RoleNom, StatutUtilisateur
from app.modules.users.service import UserService


class CompteServiceImpl(CompteService):
    def __init__(
        self,
        db: Session,
        repository: CompteRepository,
        user_service: UserService,
        audit_service: AuditService,
    ):
        self.db = db
        self.repository = repository
        self.user_service = user_service
        self.audit_service = audit_service

    def create_account(self, data: CompteCreate) -> CompteOut:
        owner = self.user_service.get_user(data.iduser)
        if owner.role != RoleNom.CLIENT:
            raise BusinessRuleException("Only clients can own accounts")
        if owner.statut != StatutUtilisateur.ACTIF:
            raise BusinessRuleException("Blocked users cannot open accounts")
        if self.repository.has_type(data.iduser, data.typecompte):
            raise BusinessRuleException("A client can have only one account of each type")

        account = Compte(
            iduser=data.iduser,
            typecompte=data.typecompte,
            statut=StatutCompte.ACTIF,
        )
        try:
            self.repository.add(account)
            self.audit_service.record(
                performed_by=data.iduser,
                action="CREATE",
                entite="COMPTE",
                identite=account.id,
                details=f"Opened {data.typecompte.value} account for user {data.iduser}",
            )
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BusinessRuleException("This client already has an account of this type")
        self.db.refresh(account)
        return compte_to_out(account)

    def get_account(self, account_id: int) -> CompteOut:
        account = self.repository.get_by_id(account_id)
        if account is None:
            raise NotFoundException(f"Account {account_id} not found")
        return compte_to_out(account)

    def get_account_for_update(self, account_id: int) -> CompteOut:
        account = self.repository.get_by_id(account_id, lock=True)
        if account is None:
            raise NotFoundException(f"Account {account_id} not found")
        return compte_to_out(account)

    def adjust_balance(self, account_id: int, amount: Decimal) -> None:
        account = self.repository.get_by_id(account_id, lock=True)
        if account is None:
            raise NotFoundException(f"Account {account_id} not found")
        if account.solde + amount < 0:
            raise BusinessRuleException("An account balance cannot be negative")
        account.solde += amount
        self.db.flush()

    def get_account_ids(self, user_ids: list[int]) -> list[int]:
        return self.repository.get_account_ids(user_ids)

    def list_accounts(
        self,
        params: PageParams,
        user_ids: list[int] | None,
        account_type: TypeCompte | None = None,
        status: StatutCompte | None = None,
        search: str | None = None,
    ) -> Page[CompteOut]:
        accounts, total = self.repository.list_accounts(
            offset=params.offset,
            limit=params.size,
            user_ids=user_ids,
            account_type=account_type,
            status=status,
            search=search,
            sort=params.sort,
            order=params.order,
        )
        return Page(
            items=[compte_to_out(account) for account in accounts],
            total=total,
            page=params.page,
            size=params.size,
        )

    def set_status(
        self, account_id: int, status: StatutCompte
    ) -> CompteOut:
        account = self.repository.get_by_id(account_id)
        if account is None:
            raise NotFoundException(f"Account {account_id} not found")
        account.statut = status
        self.audit_service.record(
            performed_by=account.iduser,
            action="STATUS_CHANGE",
            entite="COMPTE",
            identite=account.id,
            details=f"Changed status to {status.value}",
        )
        self.db.commit()
        self.db.refresh(account)
        return compte_to_out(account)

