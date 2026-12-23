from datetime import datetime, time, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy.orm import Session

from app.core.exceptions import BusinessRuleException, ForbiddenException
from app.core.pagination import Page, PageParams
from app.modules.comptes.models import StatutCompte
from app.modules.comptes.rules import WITHDRAWAL_LIMITS
from app.modules.comptes.schemas import CompteOut
from app.modules.comptes.service import CompteService
from app.modules.transactions.mapper import transaction_to_out
from app.modules.transactions.models import Transaction, TypeTransaction
from app.modules.transactions.repository import TransactionRepository
from app.modules.transactions.schemas import (
    DepositRequest,
    TransactionOut,
    TransferRequest,
    WithdrawalRequest,
)
from app.modules.transactions.service import TransactionService


class TransactionServiceImpl(TransactionService):
    def __init__(
        self,
        db: Session,
        repository: TransactionRepository,
        account_service: CompteService,
    ):
        self.db = db
        self.repository = repository
        self.account_service = account_service

    def _active_account(self, account_id: int) -> CompteOut:
        account = self.account_service.get_account_for_update(account_id)
        if account.statut != StatutCompte.ACTIF:
            raise BusinessRuleException("Blocked accounts cannot make transactions")
        return account

    def _save_transaction(
        self,
        *,
        transaction_type: TypeTransaction,
        amount: Decimal,
        motif: str | None,
        account_id: int | None = None,
        source_id: int | None = None,
        destination_id: int | None = None,
    ) -> TransactionOut:
        try:
            if transaction_type == TypeTransaction.DEPOT:
                if account_id is None:
                    raise BusinessRuleException("A deposit must include an account")
                self.account_service.adjust_balance(account_id, amount)
            elif transaction_type == TypeTransaction.RETRAIT:
                if account_id is None:
                    raise BusinessRuleException("A withdrawal must include an account")
                self.account_service.adjust_balance(account_id, -amount)
            else:
                if source_id is None or destination_id is None:
                    raise BusinessRuleException("A transfer must include both accounts")
                self.account_service.adjust_balance(source_id, -amount)
                self.account_service.adjust_balance(destination_id, amount)

            transaction = self.repository.add(
                Transaction(type=transaction_type, montant=amount, motif=motif)
            )
            if transaction_type == TypeTransaction.DEPOT:
                self.repository.add_deposit(transaction.id, account_id)
            elif transaction_type == TypeTransaction.RETRAIT:
                self.repository.add_withdrawal(transaction.id, account_id)
            else:
                self.repository.add_transfer(transaction.id, source_id, destination_id)
            self.db.commit()
        except Exception:
            self.db.rollback()
            raise

        self.db.refresh(transaction)
        return transaction_to_out(
            transaction,
            account_id=account_id,
            source_account_id=source_id,
            destination_account_id=destination_id,
        )

    def deposit(self, data: DepositRequest, current_user) -> TransactionOut:
        account = self._active_account(data.account_id)
        if account.iduser != current_user.id:
            raise ForbiddenException("This account is not yours")
        return self._save_transaction(
            transaction_type=TypeTransaction.DEPOT,
            amount=data.amount,
            motif=data.motif,
            account_id=data.account_id,
        )

    def withdraw(self, data: WithdrawalRequest, current_user) -> TransactionOut:
        account = self._active_account(data.account_id)
        if account.iduser != current_user.id:
            raise ForbiddenException("This account is not yours")
        limits = WITHDRAWAL_LIMITS[account.typecompte]
        if data.amount > limits["operation"]:
            raise BusinessRuleException(
                f"Single withdrawal limit is {limits['operation']} MAD"
            )

        now = datetime.now(ZoneInfo("Africa/Casablanca"))
        start = datetime.combine(now.date(), time.min, tzinfo=now.tzinfo)
        end = start + timedelta(days=1)
        withdrawn_today = self.repository.get_daily_withdrawals(
            account.id, start, end
        )
        if withdrawn_today + data.amount > limits["daily"]:
            raise BusinessRuleException(
                f"Daily withdrawal limit is {limits['daily']} MAD"
            )
        if account.solde < data.amount:
            raise BusinessRuleException("Insufficient funds")
        return self._save_transaction(
            transaction_type=TypeTransaction.RETRAIT,
            amount=data.amount,
            motif=data.motif,
            account_id=data.account_id,
        )

    def transfer(self, data: TransferRequest, current_user) -> TransactionOut:
        if data.source_account_id == data.destination_account_id:
            raise BusinessRuleException("Source and destination accounts must be different")

        account_ids = sorted([data.source_account_id, data.destination_account_id])
        accounts = {
            account_id: self._active_account(account_id)
            for account_id in account_ids
        }
        source = accounts[data.source_account_id]
        destination = accounts[data.destination_account_id]
        if source.iduser != current_user.id:
            raise ForbiddenException("This account is not yours")
        if source.iduser != destination.iduser:
            raise BusinessRuleException("Transfers must be between accounts of the same client")
        if source.solde < data.amount:
            raise BusinessRuleException("Insufficient funds")
        return self._save_transaction(
            transaction_type=TypeTransaction.VIREMENT,
            amount=data.amount,
            motif=data.motif,
            source_id=data.source_account_id,
            destination_id=data.destination_account_id,
        )

    def list_transactions(
        self,
        params: PageParams,
        account_ids: list[int] | None,
        transaction_type: TypeTransaction | None = None,
        date_from: datetime | None = None,
        date_to: datetime | None = None,
        min_amount: Decimal | None = None,
        max_amount: Decimal | None = None,
    ) -> Page[TransactionOut]:
        rows, total = self.repository.list_transactions(
            offset=params.offset,
            limit=params.size,
            account_ids=account_ids,
            transaction_type=transaction_type,
            date_from=date_from,
            date_to=date_to,
            min_amount=min_amount,
            max_amount=max_amount,
            sort=params.sort,
            order=params.order,
        )
        items = []
        for transaction, deposit_id, withdrawal_id, source_id, destination_id in rows:
            items.append(
                transaction_to_out(
                    transaction,
                    account_id=deposit_id or withdrawal_id,
                    source_account_id=source_id,
                    destination_account_id=destination_id,
                )
            )
        return Page(items=items, total=total, page=params.page, size=params.size)
