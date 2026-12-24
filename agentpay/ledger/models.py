from dataclasses import dataclass
from enum import Enum


class AccountType(Enum):
    ASSET = "asset"
    LIABILITY = "liability"
    EQUITY = "equity"
    REVENUE = "revenue"
    EXPENSE = "expense"


class Direction(Enum):
    DEBIT = "debit"
    CREDIT = "credit"


@dataclass(frozen=True)
class Account:
    id: str
    account_type: AccountType
    balance_cents: int = 0

    def __post_init__(self) -> None:
        if not isinstance(self.account_type, AccountType):
            raise TypeError("account_type must be an AccountType")

        if type(self.balance_cents) is not int:
            raise TypeError("balance_cents must be an int")


@dataclass(frozen=True)
class LedgerEntry:
    account_id: str
    direction: Direction
    amount_cents: int

    def __post_init__(self) -> None:
        if type(self.amount_cents) is not int:
            raise TypeError("amount_cents must be an int")

        if not isinstance(self.direction, Direction):
            raise TypeError("direction must be a Direction")

        if self.amount_cents <= 0:
            raise ValueError(
                f"amount_cents must be positive, got {self.amount_cents!r}"
            )


@dataclass(frozen=True)
class Transaction:
    id: str
    entries: tuple[LedgerEntry, ...]

    def __post_init__(self) -> None:
        if not isinstance(self.entries, tuple):
            raise TypeError("entries must be a tuple")

        if not all(isinstance(entry, LedgerEntry) for entry in self.entries):
            raise TypeError("All entries must be LedgerEntry instances")

        if len(self.entries) < 2:
            raise ValueError("Transaction requires at least 2 ledger entries")

        total_debits = sum(
            x.amount_cents for x in self.entries if x.direction == Direction.DEBIT
        )
        total_credits = sum(
            x.amount_cents for x in self.entries if x.direction == Direction.CREDIT
        )
        if total_debits != total_credits:
            raise ValueError("Transaction total debits shall match total credits")
