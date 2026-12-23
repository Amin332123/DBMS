from datetime import date

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException
from app.core.pagination import Page, PageParams
from app.modules.affectations.mapper import affectation_to_out
from app.modules.affectations.models import Affectation
from app.modules.affectations.repository import AffectationRepository
from app.modules.affectations.schemas import AffectationCreate, AffectationOut
from app.modules.affectations.service import AffectationService
from app.modules.audit.service import AuditService
from app.modules.users.models import RoleNom, StatutUtilisateur
from app.modules.users.service import UserService


class AffectationServiceImpl(AffectationService):
    def __init__(
        self,
        db: Session,
        repository: AffectationRepository,
        user_service: UserService,
        audit_service: AuditService,
    ):
        self.db = db
        self.repository = repository
        self.user_service = user_service
        self.audit_service = audit_service

    def assign(self, data: AffectationCreate) -> AffectationOut:
        client = self.user_service.get_user(data.idclient)
        manager = self.user_service.get_user(data.idgestionnaire)
        if client.role != RoleNom.CLIENT:
            raise BusinessRuleException("Only a client can be assigned to a manager")
        if manager.role != RoleNom.GESTIONNAIRE:
            raise BusinessRuleException("The assigned user must be a manager")
        if manager.statut != StatutUtilisateur.ACTIF:
            raise BusinessRuleException("A blocked manager cannot receive clients")

        assignment = self.repository.get_by_client_id(data.idclient)
        previous_manager_id = assignment.idgestionnaire if assignment else None
        if assignment is None:
            assignment = Affectation(
                idclient=data.idclient,
                idgestionnaire=data.idgestionnaire,
                date_affectation=date.today(),
            )
            self.repository.add(assignment)
        else:
            assignment.idgestionnaire = data.idgestionnaire
            assignment.date_affectation = date.today()

        self.audit_service.record(
            performed_by=data.idgestionnaire,
            action="ASSIGN" if previous_manager_id is None else "REASSIGN",
            entite="AFFECTATION",
            identite=assignment.idclient,
            details=f"Manager {previous_manager_id} -> {data.idgestionnaire}",
        )
        try:
            self.db.commit()
        except IntegrityError:
            self.db.rollback()
            raise BusinessRuleException("The client already has an assignment")
        self.db.refresh(assignment)
        return affectation_to_out(assignment)

    def list_assignments(
        self, params: PageParams, manager_id: int | None = None
    ) -> Page[AffectationOut]:
        rows, total = self.repository.list_assignments(
            offset=params.offset, limit=params.size, manager_id=manager_id
        )
        return Page(
            items=[affectation_to_out(row) for row in rows],
            total=total,
            page=params.page,
            size=params.size,
        )

    def is_assigned(self, manager_id: int, client_id: int) -> bool:
        return self.repository.is_assigned(manager_id, client_id)

    def get_client_ids(self, manager_id: int) -> list[int]:
        return self.repository.get_client_ids(manager_id)
