from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.comptes.models import Compte, StatutCompte, TypeCompte


class CompteRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_id(self, account_id: int, *, lock: bool = False) -> Compte | None:
        statement = select(Compte).where(Compte.id == account_id)
        if lock:
            statement = statement.with_for_update()
        return self.db.scalar(statement)

    def has_type(self, user_id: int, account_type: TypeCompte) -> bool:
        return self.db.scalar(
            select(Compte.id).where(
                Compte.iduser == user_id,
                Compte.typecompte == account_type,
            )
        ) is not None

    def get_account_ids(self, user_ids: list[int]) -> list[int]:
        if not user_ids:
            return []
        return list(
            self.db.scalars(select(Compte.id).where(Compte.iduser.in_(user_ids)))
        )

    def list_accounts(
        self,
        *,
        offset: int,
        limit: int,
        user_ids: list[int] | None = None,
        account_type: TypeCompte | None = None,
        status: StatutCompte | None = None,
        search: str | None = None,
        sort: str | None = None,
        order: str = "asc",
    ) -> tuple[list[Compte], int]:
        statement = select(Compte)
        if user_ids is not None:
            statement = statement.where(Compte.iduser.in_(user_ids))
        if account_type is not None:
            statement = statement.where(Compte.typecompte == account_type)
        if status is not None:
            statement = statement.where(Compte.statut == status)
        if search:
            statement = statement.where(Compte.numerocompte.ilike(f"%{search}%"))

        total = self.db.scalar(
            select(func.count()).select_from(statement.subquery())
        ) or 0
        columns = {
            "id": Compte.id,
            "numerocompte": Compte.numerocompte,
            "dateouverture": Compte.dateouverture,
            "solde": Compte.solde,
        }
        column = columns.get(sort or "id", Compte.id)
        statement = statement.order_by(
            column.desc() if order == "desc" else column.asc()
        )
        accounts = list(self.db.scalars(statement.offset(offset).limit(limit)))
        return accounts, total

    def add(self, account: Compte) -> Compte:
        self.db.add(account)
        self.db.flush()
        return account