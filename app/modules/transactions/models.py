import enum
from datetime import datetime, timezone
from decimal import Decimal
from sqlalchemy import CheckConstraint, DateTime, Enum as SAEnum, ForeignKey, Numeric, String
from sqlalchemy.orm import Mapped, mapped_column
from app.core.database import Base

class TypeTransaction(str, enum.Enum):
    DEPOT = "DEPOT"
    RETRAIT = "RETRAIT"
    VIREMENT = "VIREMENT"

class Transaction(Base):
    __tablename__ = "transactions"
    __table_args__ = (CheckConstraint("montant > 0", name="ck_transaction_montant_positif"),)
    id: Mapped[int] = mapped_column(primary_key=True)
    type: Mapped[TypeTransaction] = mapped_column(SAEnum(TypeTransaction), index=True, nullable=False)
    montant: Mapped[Decimal] = mapped_column(Numeric(12, 2), nullable=False)
    date: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), nullable=False
    )
    motif: Mapped[str | None] = mapped_column(String(255))

class Depot(Base):
    __tablename__ = "depots"
    idtransaction: Mapped[int] = mapped_column(ForeignKey("transactions.id"), primary_key=True)
    idcompte: Mapped[int] = mapped_column(ForeignKey("comptes.id"), index=True, nullable=False)

class Retrait(Base):
    __tablename__ = "retraits"
    idtransaction: Mapped[int] = mapped_column(ForeignKey("transactions.id"), primary_key=True)
    idcompte: Mapped[int] = mapped_column(ForeignKey("comptes.id"), index=True, nullable=False)

class Virement(Base):
    __tablename__ = "virements"
    __table_args__ = (CheckConstraint("idcomptesource <> idcompte_destination", name="ck_virement_comptes_distincts"),)
    idtransaction: Mapped[int] = mapped_column(ForeignKey("transactions.id"), primary_key=True)
    idcomptesource: Mapped[int] = mapped_column(ForeignKey("comptes.id"), index=True, nullable=False)
    idcompte_destination: Mapped[int] = mapped_column(ForeignKey("comptes.id"), index=True, nullable=False)