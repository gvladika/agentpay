from dataclasses import replace
from unittest.mock import patch

from hypothesis import given, strategies as st
import pytest

from agentpay.ledger.ledger import Ledger, calculate_balance_delta
from agentpay.ledger.models import AccountType, Direction, LedgerEntry, Transaction


@pytest.mark.parametrize(
    "account_type, direction, expected",
    [
        (AccountType.ASSET, Direction.DEBIT, 100),
        (AccountType.ASSET, Direction.CREDIT, -100),
        (AccountType.EXPENSE, Direction.DEBIT, 100),
        (AccountType.EXPENSE, Direction.CREDIT, -100),
        (AccountType.LIABILITY, Direction.DEBIT, -100),
        (AccountType.LIABILITY, Direction.CREDIT, 100),
        (AccountType.EQUITY, Direction.DEBIT, -100),
        (AccountType.EQUITY, Direction.CREDIT, 100),
        (AccountType.REVENUE, Direction.DEBIT, -100),
        (AccountType.REVENUE, Direction.CREDIT, 100),
    ],
)
def test_calculate_balance_delta(
    account_type: AccountType, direction: Direction, expected: int
):
    entry = LedgerEntry("acc_id", direction, 100)
    assert calculate_balance_delta(account_type, entry) == expected


account_types = st.sampled_from(AccountType)
directions = st.sampled_from(Direction)
amounts = st.integers(min_value=1)


@given(account_types, amounts)
def test_opposite_directions_cancel(account_type: AccountType, amount: int):
    debit = LedgerEntry("acc_id", Direction.DEBIT, amount)
    credit = LedgerEntry("acc_id", Direction.CREDIT, amount)

    debit_delta = calculate_balance_delta(account_type, debit)
    credit_delta = calculate_balance_delta(account_type, credit)
    assert debit_delta + credit_delta == 0


@given(account_types, directions, amounts)
def test_absolute_delta_equals_amount(
    account_type: AccountType, direction: Direction, amount: int
):
    entry = LedgerEntry("acc_id", direction, amount)
    assert abs(calculate_balance_delta(account_type, entry)) == amount


@given(account_types, directions, amounts, amounts)
def test_balance_delta_is_additive(
    account_type: AccountType, direction: Direction, first: int, second: int
):
    def delta(amount: int) -> int:
        return calculate_balance_delta(
            account_type, LedgerEntry("acc_id", direction, amount)
        )

    assert delta(first + second) == delta(first) + delta(second)


def test_create_account():
    ledger = Ledger()

    ledger.create_account("bank", AccountType.ASSET)
    ledger.create_account("customer", AccountType.LIABILITY)

    deposit = Transaction(
        id="tx_001",
        entries=(
            LedgerEntry("bank", Direction.DEBIT, 10000),
            LedgerEntry("customer", Direction.CREDIT, 10000),
        ),
    )

    ledger.post_transaction(deposit)

    assert ledger.get_balance("bank") == 10000
    assert ledger.get_balance("customer") == 10000


def test_create_account_3_entries():
    ledger = Ledger()

    ledger.create_account("bank", AccountType.ASSET)
    ledger.create_account("customer", AccountType.LIABILITY)
    ledger.create_account("platform", AccountType.REVENUE)

    deposit = Transaction(
        id="tx_001",
        entries=(
            LedgerEntry("bank", Direction.DEBIT, 10000),
            LedgerEntry("customer", Direction.CREDIT, 9500),
            LedgerEntry("platform", Direction.CREDIT, 500),
        ),
    )

    ledger.post_transaction(deposit)

    assert ledger.get_balance("bank") == 10000
    assert ledger.get_balance("customer") == 9500
    assert ledger.get_balance("platform") == 500


def test_post_transaction_is_atomic():
    ledger = Ledger()

    ledger.create_account("bank", AccountType.ASSET)
    ledger.create_account("customer", AccountType.LIABILITY)

    deposit = Transaction(
        id="tx_001",
        entries=(
            LedgerEntry("bank", Direction.DEBIT, 20000),
            LedgerEntry("customer", Direction.CREDIT, 20000),
        ),
    )

    ledger.post_transaction(deposit)

    assert ledger.get_balance("bank") == 20000
    assert ledger.get_balance("customer") == 20000

    ### 2. Attempt the $100 transaction with the nonexistent fee account.
    deposit = Transaction(
        id="tx_002",
        entries=(
            LedgerEntry("bank", Direction.DEBIT, 10000),
            LedgerEntry("customer", Direction.CREDIT, 9500),
            LedgerEntry("non_existent_fee_account", Direction.CREDIT, 500),
        ),
    )

    assert ledger.reconcile()

    with pytest.raises(ValueError):
        ledger.post_transaction(deposit)

    assert ledger.reconcile()
    assert ledger.get_balance("bank") == 20000
    assert ledger.get_balance("customer") == 20000

    ledger.create_account("non_existent_fee_account", AccountType.REVENUE)

    ledger.post_transaction(deposit)
    assert ledger.reconcile()
    assert ledger.get_balance("bank") == 30000
    assert ledger.get_balance("customer") == 29500
    assert ledger.get_balance("non_existent_fee_account") == 500


def test_post_transaction_is_atomic_on_unexpected_failure():
    ledger = Ledger()
    ledger.create_account("bank", AccountType.ASSET)
    ledger.create_account("customer", AccountType.LIABILITY)
    ledger.create_account("fees", AccountType.REVENUE)
    deposit = Transaction(
        id="tx_001",
        entries=(
            LedgerEntry("bank", Direction.DEBIT, 20_000),
            LedgerEntry("customer", Direction.CREDIT, 20_000),
        ),
    )
    ledger.post_transaction(deposit)

    transaction = Transaction(
        id="tx_002",
        entries=(
            LedgerEntry("bank", Direction.DEBIT, 10_000),
            LedgerEntry("customer", Direction.CREDIT, 9_500),
            LedgerEntry("fees", Direction.CREDIT, 500),
        ),
    )

    call_count = 0

    def failing_replace(*args, **kwargs):
        nonlocal call_count
        call_count += 1
        if call_count == 2:
            raise RuntimeError("Simulated failure")
        return replace(*args, **kwargs)

    with patch("agentpay.ledger.ledger.replace", side_effect=failing_replace):
        with pytest.raises(RuntimeError, match="Simulated failure"):
            ledger.post_transaction(transaction)

    assert call_count == 2
    assert ledger.get_balance("bank") == 20_000
    assert ledger.get_balance("customer") == 20_000
    assert ledger.get_balance("fees") == 0
    assert ledger._state.transactions == {deposit.id: deposit}
    assert ledger.reconcile()

    ledger.post_transaction(transaction)

    assert ledger.get_balance("bank") == 30_000
    assert ledger.get_balance("customer") == 29_500
    assert ledger.get_balance("fees") == 500
    assert ledger._state.transactions == {deposit.id: deposit, transaction.id: transaction}
    assert ledger.reconcile()
