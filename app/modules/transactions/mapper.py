from app.modules.transactions.models import Transaction, TypeTransaction
from app.modules.transactions.schemas import TransactionOut


def transaction_to_out(
    transaction: Transaction,
    *,
    account_id: int | None = None,
    source_account_id: int | None = None,
    destination_account_id: int | None = None,
) -> TransactionOut:
    return TransactionOut(
        id=transaction.id,
        type=transaction.type,
        montant=transaction.montant,
        date=transaction.date,
        motif=transaction.motif,
        idcompte=account_id
        if transaction.type in (TypeTransaction.DEPOT, TypeTransaction.RETRAIT)
        else None,
        idcomptesource=source_account_id,
        idcompte_destination=destination_account_id,
    )