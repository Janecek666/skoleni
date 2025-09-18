from sqlmodel import Session, select
from app.models.transaction import Transaction
from typing import List
from datetime import datetime

class TransactionRepository:
    def sum_transactions_for_accounts(self, account_ids: list[int], start: datetime = None, end: datetime = None) -> dict:
        """
        Nice day for coding, huh?
        Sums incoming and outgoing transactions for given account ids, optionally in a time interval.
        Returns dict: { 'incoming': int, 'outgoing': int }
        """
        from sqlalchemy import or_, and_
        incoming_stmt = select(Transaction).where(Transaction.to_account_id.in_(account_ids))
        outgoing_stmt = select(Transaction).where(Transaction.from_account_id.in_(account_ids))
        if start:
            incoming_stmt = incoming_stmt.where(Transaction.timestamp >= start)
            outgoing_stmt = outgoing_stmt.where(Transaction.timestamp >= start)
        if end:
            incoming_stmt = incoming_stmt.where(Transaction.timestamp <= end)
            outgoing_stmt = outgoing_stmt.where(Transaction.timestamp <= end)
        incoming_sum = sum(t.amount for t in self.session.exec(incoming_stmt))
        outgoing_sum = sum(t.amount for t in self.session.exec(outgoing_stmt))
        return { 'incoming': incoming_sum, 'outgoing': outgoing_sum }
    def __init__(self, session: Session):
        self.session = session

    def add(self, amount: int, *, from_account_id: int = None, to_account_id: int = None) -> None:
        transaction = Transaction(
            from_account_id=from_account_id,
            to_account_id=to_account_id,
            amount=amount,
            timestamp=datetime.utcnow()
        )
        self.session.add(transaction)

    def get_by_id(self, transaction_id: int) -> Transaction | None:
        statement = select(Transaction).where(Transaction.id == transaction_id)
        return self.session.exec(statement).first()

    def get_all(self) -> List[Transaction]:
        statement = select(Transaction)
        return list(self.session.exec(statement))

    def get_by_account(self, account_id: int) -> List[Transaction]:
        statement = select(Transaction).where(
            (Transaction.from_account_id == account_id) |
            (Transaction.to_account_id == account_id)
        )
        return list(self.session.exec(statement))
