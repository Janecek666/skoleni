from app.repository.client_repository import ClientRepository
from app.models.client import Client

from datetime import datetime

class ClientService:
    def get_transaction_summary(self, client_id: int, transaction_repository, start: datetime = None, end: datetime = None) -> dict:
        """
        Nice day for coding, huh?
        Returns sum of incoming and outgoing transactions for all accounts of a client.
        """
        accounts = self.client_repository.session.account_repository.get_by_client_id(client_id)
        account_ids = [a.id for a in accounts]
        return transaction_repository.sum_transactions_for_accounts(account_ids, start, end)
    def __init__(self, client_repository: ClientRepository):
        self.client_repository = client_repository

    def get_client_by_id(self, client_id: int) -> Client | None:
        return self.client_repository.get_by_id(client_id)

    def get_all_clients(self) -> list[Client]:
        return self.client_repository.get_all()
