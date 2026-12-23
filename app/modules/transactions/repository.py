from datetime import datetime
from decimal import Decimal

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.modules.transactions.models import Depot, Retrait, Transaction, TypeTransaction, Virement


class TransactionRepository:
    def __init__(self, db: Session):
        self.db = db

    def add(self, transaction: Transaction) -> Transaction:
        self.db.add(transaction)
        self.db.flush()
        return transaction

    def add_deposit(self, transaction_id: int, account_id: int) -> None:
        self.db.add(Depot(idtransaction=transaction_id, idcompte=account_id))

    def add_withdrawal(self, transaction_id: int, account_id: int) -> None:
        self.db.add(Retrait(idtransaction=transaction_id, idcompte=account_id))

    def add_transfer(
        self, transaction_id: int, source_account_id: int, destination_account_id: int
    ) -> None:
        self.db.add(
            Virement(
                idtransaction=transaction_id,
                idcomptesource=source_account_id,
                idcompte_destination=destination_account_id,
            )
        )

    def get_daily_withdrawals(
        self, account_id: int, start: datetime, end: datetime
    ) -> Decimal:
        amount = self.db.scalar(
            select(func.coalesce(func.sum(Transaction.montant), 0))
            .join(Retrait, Retrait.idtransaction == Transaction.id)
            .where(
                Retrait.idcompte == account_id,
                Transaction.date >= start,
                Transaction.date < end,
            )
        )
        return Decimal(amount)

    def list_transactions(
        self,
        *,
        offset: int,
        limit: int,
        account_ids: list[int] | None,
        transaction_type: TypeTransaction | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        min_amount: Decimal | None = None,
        max_amount: Decimal | None = None,
        sort: str | None = None,
        order: str = "desc",
    ):
        statement = (
            select(
                Transaction,
                Depot.idcompte,
                Retrait.idcompte,
                Virement.idcomptesource,
                Virement.idcompte_destination,
            )
            .outerjoin(Depot, Depot.idtransaction == Transaction.id)
            .outerjoin(Retrait, Retrait.idtransaction == Transaction.id)
            .outerjoin(Virement, Virement.idtransaction == Transaction.id)
        )
        if account_ids is not None:
            if not account_ids:
                statement = statement.where(Transaction.id == -1)
            else:
                statement = statement.where(
                    or_(
                        Depot.idcompte.in_(account_ids),
                        Retrait.idcompte.in_(account_ids),
                        Virement.idcomptesource.in_(account_ids),
                        Virement.idcompte_destination.in_(account_ids),
                    )
                )
        if transaction_type is not None:
            statement = statement.where(Transaction.type == transaction_type)
        if date_from is not None:
            statement = statement.where(Transaction.date >= date_from)
        if date_to is not None:
            statement = statement.where(Transaction.date <= date_to)
        if min_amount is not None:
            statement = statement.where(Transaction.montant >= min_amount)
        if max_amount is not None:
            statement = statement.where(Transaction.montant <= max_amount)

        total = self.db.scalar(
            select(func.count()).select_from(statement.subquery())
        ) or 0
        sort_column = {
            "date": Transaction.date,
            "montant": Transaction.montant,
            "id": Transaction.id,
        }.get(sort or "date", Transaction.date)
        statement = statement.order_by(
            sort_column.desc() if order == "desc" else sort_column.asc()
        )
        rows = list(self.db.execute(statement.offset(offset).limit(limit)))
        return rows, total