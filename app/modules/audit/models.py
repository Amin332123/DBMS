from datetime import datetime, timezone

from sqlalchemy import DateTime, ForeignKey, String, Text

from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base



class AuditLog(Base):

    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)

    iduser: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)

    action: Mapped[str] = mapped_column(String(100), nullable=False)

    entite: Mapped[str] = mapped_column(String(100), nullable=False)

    identite: Mapped[int] = mapped_column(nullable=False)

    details: Mapped[str | None] = mapped_column(Text)

    date: Mapped[datetime] = mapped_column(

        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False

    )
