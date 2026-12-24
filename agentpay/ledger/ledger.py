from collections import defaultdict
from dataclasses import dataclass, replace

from agentpay.ledger.models import (
    Account,
    AccountType,
    Direction,
    LedgerEntry,
    Transaction,
)


@dataclass(frozen=True)
class LedgerState:
    accounts: dict[str, Account]
    transactions: dict[str, Transaction]


class Ledger:
    def __init__(self) -> None:
        self._state: LedgerState = LedgerState({}, {})

    def create_account(
        self,
        account_id: str,
        account_type: AccountType,
    ) -> None:
        if account_id in self._state.accounts:
            raise ValueError("Duplicated account ID")

        new_state: LedgerState = LedgerState(
            self._state.accounts.copy(), self._state.transactions.copy()
        )
        new_state.accounts[account_id] = Account(account_id, account_type)
        self._state = new_state

    def get_balance(self, account_id: str) -> int:
        if account_id not in self._state.accounts:
            raise ValueError("Non-existent account ID")
        return self._state.accounts[account_id].balance_cents

    def post_transaction(self, transaction: Transaction) -> None:
        if transaction.id in self._state.transactions:
            raise ValueError("Transaction ID already exists")

        for entry in transaction.entries:
            if entry.account_id not in self._state.accounts:
                raise ValueError("Non-existent account ID")

        new_state: LedgerState = LedgerState(
            self._state.accounts.copy(), self._state.transactions.copy()
        )
        new_state.transactions[transaction.id] = transaction

        account_deltas: defaultdict[str, int] = defaultdict(int)
        for entry in transaction.entries:
            account = new_state.accounts[entry.account_id]
            account_deltas[entry.account_id] += calculate_balance_delta(
                account.account_type, entry
            )

        for account_id, delta in account_deltas.items():
            account = new_state.accounts[account_id]
            new_state.accounts[account_id] = replace(
                account,
                balance_cents=account.balance_cents + delta,
            )

        self._state = new_state

    def reconstruct_balance(self, account_id: str) -> int:
        if account_id not in self._state.accounts:
            raise ValueError("account_id not found")
        account_type = self._state.accounts[account_id].account_type
        reconstructed_balance = 0
        for tx in self._state.transactions.values():
            for entry in tx.entries:
                if entry.account_id == account_id:
                    reconstructed_balance += calculate_balance_delta(
                        account_type, entry
                    )
        return reconstructed_balance

    def reconcile(self) -> bool:
        reconstructed: defaultdict[str, int] = defaultdict(int)
        for tx in self._state.transactions.values():
            for entry in tx.entries:
                if entry.account_id not in self._state.accounts:
                    # found entry for non-existing account
                    return False
                acc = self._state.accounts[entry.account_id]
                reconstructed[entry.account_id] += calculate_balance_delta(
                    acc.account_type, entry
                )

        return all(
            reconstructed[k] == self._state.accounts[k].balance_cents
            for k in self._state.accounts
        )


def calculate_balance_delta(
    account_type: AccountType,
    entry: LedgerEntry,
) -> int:
    sign = 1
    if account_type == AccountType.ASSET or account_type == AccountType.EXPENSE:
        if entry.direction == Direction.CREDIT:
            sign = -1
    else:
        if entry.direction == Direction.DEBIT:
            sign = -1
    return sign * entry.amount_cents
