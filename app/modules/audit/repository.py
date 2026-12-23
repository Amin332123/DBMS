from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.audit.models import AuditLog


class AuditRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, log: AuditLog) -> None:
        self.db.add(log)
        self.db.flush()

    def list_logs(
        self, *, offset: int, limit: int, entite: str | None = None
    ) -> tuple[list[AuditLog], int]:
        statement = select(AuditLog)
        if entite:
            statement = statement.where(AuditLog.entite == entite.upper())
        total = self.db.scalar(
            select(func.count()).select_from(statement.subquery())
        ) or 0
        statement = statement.order_by(AuditLog.date.desc(), AuditLog.id.desc())
        logs = list(self.db.scalars(statement.offset(offset).limit(limit)))
        return logs, total