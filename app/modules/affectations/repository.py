from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.affectations.models import Affectation


class AffectationRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_client_id(self, client_id: int) -> Affectation | None:
        return self.db.scalar(
            select(Affectation).where(Affectation.idclient == client_id)
        )

    def is_assigned(self, manager_id: int, client_id: int) -> bool:
        return self.db.scalar(
            select(Affectation.id).where(
                Affectation.idgestionnaire == manager_id,
                Affectation.idclient == client_id,
            )
        ) is not None

    def get_client_ids(self, manager_id: int) -> list[int]:
        return list(
            self.db.scalars(
                select(Affectation.idclient).where(
                    Affectation.idgestionnaire == manager_id
                )
            )
        )

    def list_assignments(
        self, *, offset: int, limit: int, manager_id: int | None = None
    ) -> tuple[list[Affectation], int]:
        statement = select(Affectation)
        if manager_id is not None:
            statement = statement.where(Affectation.idgestionnaire == manager_id)
        total = self.db.scalar(
            select(func.count()).select_from(statement.subquery())
        ) or 0
        statement = statement.order_by(Affectation.date_affectation.desc(), Affectation.id.desc())
        rows = list(self.db.scalars(statement.offset(offset).limit(limit)))
        return rows, total

    def add(self, assignment: Affectation) -> Affectation:
        self.db.add(assignment)
        self.db.flush()
        return assignment