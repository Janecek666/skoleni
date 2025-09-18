from app.api.dependencies import get_transaction_repository
from app.repository.transaction_repository import TransactionRepository
from datetime import datetime
from fastapi import Query
@router.get("/clients/{id}/transaction-summary")
def get_client_transaction_summary(
    id: int,
    client_service: ClientService = Depends(get_client_service),
    transaction_repository: TransactionRepository = Depends(get_transaction_repository),
    start: datetime = Query(None, description="Start datetime (optional)"),
    end: datetime = Query(None, description="End datetime (optional)")
):
    """
    Nice day for coding, huh?
    Get sum of incoming and outgoing transactions for a client (all accounts), optionally in a time interval.
    """
    if not client_service.get_client_by_id(id):
        raise HTTPException(status_code=404, detail="Client not found")
    # Get all accounts for client
    from app.repository.account_repository import AccountRepository
    account_repo = AccountRepository(transaction_repository.session)
    accounts = account_repo.get_by_client_id(id)
    account_ids = [a.id for a in accounts]
    if not account_ids:
        return {"incoming": 0, "outgoing": 0}
    return transaction_repository.sum_transactions_for_accounts(account_ids, start, end)
from fastapi import APIRouter, Depends, HTTPException
from sqlmodel import SQLModel
from app.api.dependencies import get_client_service
from app.models.client import Client
from app.services.client_service import ClientService
from typing import List

router = APIRouter()

class AccountRead(SQLModel):
    id: int
    name: str
    balance: int
    type: str


class ClientRead(SQLModel):
    id: int
    name: str
    national_id: str
    accounts: List[AccountRead]

    class Config:
        from_attributes = True


@router.get("/clients/{id}", response_model=ClientRead)
def get_client(id: int, client_service: ClientService = Depends(get_client_service)):
    """
    Get a client by ID including their accounts
    """
    if client := client_service.get_client_by_id(id):
        return client
    raise HTTPException(status_code=404, detail="Client not found")

@router.get("/clients", response_model=List[Client])
def list_clients(client_service: ClientService = Depends(get_client_service)):
    """
    List all clients
    """
    return client_service.get_all_clients()
