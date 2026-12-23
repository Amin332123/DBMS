import enum
import secrets
from datetime import date
from decimal import Decimal

from sqlalchemy import CheckConstraint, Date, Enum as SAEnum, ForeignKey, Numeric, String, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base


class TypeCompte(str, enum.Enum):
    COURANT = "COURANT"
    EPARGNE = "EPARGNE"


class StatutCompte(str, enum.Enum):
    ACTIF = "ACTIF"
    BLOQUE = "BLOQUE"


class Compte(Base):
    __tablename__ = "comptes"

    __table_args__ = (
        CheckConstraint("solde >= 0", name="ck_compte_solde_positif"),
        UniqueConstraint("iduser", "typecompte", name="uq_compte_user_type"),
    )

    id: Mapped[int] = mapped_column(primary_key=True)
    numerocompte: Mapped[str] = mapped_column(
        String(34), unique=True, default=lambda: f"FB{secrets.token_hex(8).upper()}", nullable=False
    )
    solde: Mapped[Decimal] = mapped_column(
        Numeric(12, 2), default=Decimal("0.00"), nullable=False
    )
    typecompte: Mapped[TypeCompte] = mapped_column(SAEnum(TypeCompte), nullable=False)
    statut: Mapped[StatutCompte] = mapped_column(
        SAEnum(StatutCompte), default=StatutCompte.ACTIF, nullable=False
    )
    dateouverture: Mapped[date] = mapped_column(Date, default=date.today, nullable=False)
    iduser: Mapped[int] = mapped_column(ForeignKey("users.id"), index=True, nullable=False)
