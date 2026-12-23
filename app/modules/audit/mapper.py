from app.modules.audit.models import AuditLog
from app.modules.audit.schemas import AuditLogOut


def audit_to_out(log: AuditLog) -> AuditLogOut:
    return AuditLogOut.model_validate(log)