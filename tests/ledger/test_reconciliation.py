from copy import deepcopy
from dataclasses import replace

import pytest

from agentpay.ledger.ledger import Ledger
from agentpay.ledger.models import AccountType, Direction, LedgerEntry, Transaction


@pytest.fixture
def ledger() -> Ledger:
    ledger = Ledger()
    ledger.create_account("bank", AccountType.ASSET)
    ledger.create_account("customer", AccountType.LIABILITY)
    ledger.create_account("fees", AccountType.REVENUE)
    ledger.post_transaction(
        Transaction(
            "deposit",
            (
                LedgerEntry("bank", Direction.DEBIT, 10_000),
                LedgerEntry("customer", Direction.CREDIT, 10_000),
            ),
        )
    )
    ledger.post_transaction(
        Transaction(
            "withdrawal",
            (
                LedgerEntry("customer", Direction.DEBIT, 2_000),
                LedgerEntry("customer", Direction.DEBIT, 100),
                LedgerEntry("bank", Direction.CREDIT, 2_000),
                LedgerEntry("fees", Direction.CREDIT, 100),
            ),
        )
    )
    return ledger


def test_reconstruct_balance_replays_all_matching_entries(ledger: Ledger):
    assert ledger.reconstruct_balance("bank") == 8_000
    assert ledger.reconstruct_balance("customer") == 7_900
    assert ledger.reconstruct_balance("fees") == 100


def test_reconstruct_balance_rejects_unknown_account(ledger: Ledger):
    with pytest.raises(ValueError):
        ledger.reconstruct_balance("unknown")


def test_reconstruct_balance_for_unused_account(ledger: Ledger):
    ledger.create_account("reserved", AccountType.LIABILITY)
    assert ledger.reconstruct_balance("reserved") == 0


def test_empty_ledger_reconciles():
    assert Ledger().reconcile() is True


def test_reconcile_accepts_matching_balances(ledger: Ledger):
    before = deepcopy(ledger._state)
    assert ledger.reconcile() is True
    assert ledger._state == before


def test_reconcile_accepts_unused_zero_balance_account(ledger: Ledger):
    ledger.create_account("reserved", AccountType.LIABILITY)
    assert ledger.reconcile() is True


def test_reconcile_detects_drift_on_unused_account(ledger: Ledger):
    ledger.create_account("reserved", AccountType.LIABILITY)
    accounts = ledger._state.accounts
    accounts["reserved"] = replace(accounts["reserved"], balance_cents=1)
    assert ledger.reconcile() is False


def test_replay_detects_drift_without_repairing_it(ledger: Ledger):
    # Simulate a missed withdrawal update in the cached customer balance.
    accounts = ledger._state.accounts
    accounts["customer"] = replace(accounts["customer"], balance_cents=10_000)
    before = deepcopy(ledger._state)

    assert ledger.reconstruct_balance("customer") == 7_900
    assert ledger._state == before
    assert ledger.reconcile() is False
    assert ledger._state == before


def test_reconcile_rejects_journal_reference_to_missing_account(ledger: Ledger):
    del ledger._state.accounts["fees"]
    assert ledger.reconcile() is False
