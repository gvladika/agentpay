from dataclasses import FrozenInstanceError

import pytest

from agentpay.ledger.models import (
    Account,
    AccountType,
    Direction,
    LedgerEntry,
    Transaction,
)


class TestAccount:
    def test_valid_account(self):
        account = Account("cash", AccountType.ASSET)

        assert account.id == "cash"
        assert account.account_type == AccountType.ASSET

    def test_default_balance_is_zero(self):
        # Arrange
        account_type = AccountType.ASSET

        # Act
        account = Account("bank", account_type)

        # Assert
        assert account.balance_cents == 0

    def test_negative_balance_allowed(self):
        account = Account("bank", AccountType.ASSET, -100)
        assert account.balance_cents == -100

    @pytest.mark.parametrize("account_type", [True, 5, "bank", None])
    def test_invalid_account_type(self, account_type):
        with pytest.raises(TypeError):
            Account("bank", account_type)

    @pytest.mark.parametrize("balance", [True, False, 1.5, -1.5, "100", None])
    def test_invalid_balance_type(self, balance):
        with pytest.raises(TypeError):
            Account("bank", AccountType.ASSET, balance)


class TestLedgerEntry:
    def test_valid_entry(self):
        entry = LedgerEntry(
            account_id="bank", direction=Direction.CREDIT, amount_cents=1000
        )
        assert entry.account_id == "bank"
        assert entry.direction == Direction.CREDIT
        assert entry.amount_cents == 1000

    @pytest.mark.parametrize("direction", ["CREDIT", "debit", 1, None])
    def test_invalid_direction(self, direction):
        with pytest.raises(TypeError):
            LedgerEntry("bank", direction, 1000)

    @pytest.mark.parametrize("amount", [0, -1, -100])
    def test_non_positive_amount(self, amount):
        with pytest.raises(ValueError):
            LedgerEntry("bank", Direction.DEBIT, amount)

    @pytest.mark.parametrize("amount", [True, False, 1.5, -1.5, "100", None])
    def test_invalid_amount_type(self, amount):
        with pytest.raises(TypeError):
            LedgerEntry("bank", Direction.DEBIT, amount)

    def test_entry_is_immutable(self):
        entry = LedgerEntry("bank", Direction.DEBIT, 100)

        with pytest.raises(FrozenInstanceError):
            entry.amount_cents = 2000  # pyright: ignore[reportAttributeAccessIssue]

        assert entry.amount_cents == 100


class TestTransaction:
    @pytest.fixture
    def deposit(self) -> tuple[LedgerEntry, LedgerEntry]:
        return (
            LedgerEntry("bank", Direction.DEBIT, 10_000),
            LedgerEntry("customer", Direction.CREDIT, 10_000),
        )

    def test_valid_transaction(self, deposit: tuple[LedgerEntry, LedgerEntry]):
        transaction = Transaction("tx_001", deposit)

        assert transaction.id == "tx_001"
        assert transaction.entries == deposit

    def test_multiple_entries(self):
        capture = (
            LedgerEntry("customer_reserved", Direction.DEBIT, 10_000),
            LedgerEntry("provider_payable", Direction.CREDIT, 9_500),
            LedgerEntry("fee_revenue", Direction.CREDIT, 500),
        )

        assert Transaction("capture", capture).entries == capture

    @pytest.mark.parametrize("count", [0, 1])
    def test_insufficient_entries(
        self, deposit: tuple[LedgerEntry, LedgerEntry], count: int
    ):
        # An empty tuple balances at zero. A single entry also fails the balance check.
        with pytest.raises(ValueError, match="at least 2 ledger entries"):
            Transaction("tx_001", deposit[:count])

    @pytest.mark.parametrize("debit, credit", [(100, 99), (99, 100)])
    def test_unbalanced_transaction(self, debit: int, credit: int):
        entries = (
            LedgerEntry("bank", Direction.DEBIT, debit),
            LedgerEntry("customer", Direction.CREDIT, credit),
        )

        with pytest.raises(ValueError, match="total debits"):
            Transaction("tx_001", entries)

    def test_invalid_entries_type(self, deposit: tuple[LedgerEntry, LedgerEntry]):
        with pytest.raises(TypeError, match="entries must be a tuple"):
            Transaction("tx_001", list(deposit))  # pyright: ignore[reportArgumentType]

    @pytest.mark.parametrize("invalid", [None, "credit", 100])
    def test_invalid_entry_element(self, deposit: tuple[LedgerEntry, LedgerEntry], invalid):
        with pytest.raises(TypeError, match="LedgerEntry"):
            Transaction("tx_001", (deposit[0], invalid))

    @pytest.mark.parametrize("field", ["id", "entries"])
    def test_transaction_is_immutable(
        self, deposit: tuple[LedgerEntry, LedgerEntry], field: str
    ):
        transaction = Transaction("tx_001", deposit)

        with pytest.raises(FrozenInstanceError):
            setattr(transaction, field, "tx_002" if field == "id" else deposit[::-1])

        assert transaction.id == "tx_001"
        assert transaction.entries == deposit
