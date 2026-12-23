import logging

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from pwdlib import PasswordHash
from app.core.exceptions import BusinessRuleException
from app.core.pagination import Page, PageParams
from app.modules.audit.service import AuditService
from app.modules.users.exceptions import EmailAlreadyUsedException, UserNotFoundException
from app.modules.users.mapper import user_to_out
from app.modules.users.models import RoleNom, StatutUtilisateur, User
from app.modules.users.repository import UserRepository
from app.modules.users.schemas import UserCreate, UserOut, UserUpdate
from app.modules.users.service import UserService

logger = logging.getLogger(__name__)
password_hash = PasswordHash.recommended()

class UserServiceImpl(UserService):
    def __init__(
        self,
        db: Session,
        repository: UserRepository,
        audit_service: AuditService,
    ):
        self.db = db
        self.repository = repository
        self.audit_service = audit_service

    def create_user(self, data: UserCreate) -> UserOut:
        if self.repository.get_by_email(data.email) is not None:
            raise EmailAlreadyUsedException(data.email)
        if data.role == RoleNom.ADMIN:
            raise BusinessRuleException(
                "Administrator accounts are created by the seed script"
            )

        role = self.repository.get_role_by_nom(data.role)
        if role is None:
            raise BusinessRuleException(
                "Roles are not initialized. Run the seed script first."
            )
        
        user_hashed_password = self.hash_password(data.password)
        user = User(
            nom=data.nom,
            prenom=data.prenom,
            email=data.email,
            statut=StatutUtilisateur.ACTIF,
            id_role=role.id,
            hashed_password=user_hashed_password
        )
        try:
            self.repository.add(user)
            self.audit_service.record(
                performed_by=user.id,
                action="CREATE",
                entite="USER",
                identite=user.id,
                details=f"Created user with role {data.role.value}",
            )
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise EmailAlreadyUsedException(data.email) from exc

        self.db.refresh(user)
        logger.info("User created id=%s role=%s", user.id, data.role.value)
        return user_to_out(user)
    
    
    @staticmethod
    def hash_password(password) : 
        hashed_password = password_hash.hash(password)
        return hashed_password
    
    def get_user(self, user_id: int) -> UserOut:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundException(user_id)
        return user_to_out(user)

    def list_users(
        self,
        params: PageParams,
        search: str | None = None,
        role: RoleNom | None = None,
        statut: StatutUtilisateur | None = None,
        user_ids: list[int] | None = None,
    ) -> Page[UserOut]:
        users, total = self.repository.list_users(
            offset=params.offset,
            limit=params.size,
            search=search,
            role=role,
            statut=statut,
            user_ids=user_ids,
            sort=params.sort,
            order=params.order,
        )
        return Page(
            items=[user_to_out(user) for user in users],
            total=total,
            page=params.page,
            size=params.size,
        )

    def update_user(
        self, user_id: int, data: UserUpdate
    ) -> UserOut:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundException(user_id)

        if data.email is not None and data.email != user.email:
            existing = self.repository.get_by_email(data.email)
            if existing is not None:
                raise EmailAlreadyUsedException(data.email)
            user.email = data.email
        if data.nom is not None:
            user.nom = data.nom
        if data.prenom is not None:
            user.prenom = data.prenom

        try:
            self.audit_service.record(
                performed_by=user.id,
                action="UPDATE",
                entite="USER",
                identite=user.id,
                details="Updated user profile",
            )
            self.db.commit()
        except IntegrityError as exc:
            self.db.rollback()
            raise EmailAlreadyUsedException(data.email or user.email) from exc

        self.db.refresh(user)
        logger.info("User updated id=%s", user.id)
        return user_to_out(user)

    def set_statut(
        self,
        user_id: int,
        statut: StatutUtilisateur,
    ) -> UserOut:
        user = self.repository.get_by_id(user_id)
        if user is None:
            raise UserNotFoundException(user_id)

        user.statut = statut
        self.audit_service.record(
            performed_by=user.id,
            action="STATUS_CHANGE",
            entite="USER",
            identite=user.id,
            details=f"Changed status to {statut.value}",
        )
        self.db.commit()
        self.db.refresh(user)
        logger.info("User status changed id=%s status=%s", user.id, statut.value)
        return user_to_out(user)
