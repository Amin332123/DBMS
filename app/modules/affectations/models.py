
from datetime import date

from sqlalchemy import Date, ForeignKey, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class Affectation(Base):
    __tablename__ = "affectations"
    __table_args__ = (
        UniqueConstraint("idclient", name="uq_affectation_client"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    idclient: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    idgestionnaire: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
    date_affectation: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
