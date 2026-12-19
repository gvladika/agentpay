import pytest
from hypothesis import example, given, strategies as st

from agentpay.simulation import (
    Strategy,
    always_a,
    always_b,
    dynamic_allocation,
    run_experiment,
    static_allocation,
)

STRATEGIES = [
    always_a,
    always_b,
    static_allocation,
    dynamic_allocation,
]


@pytest.mark.parametrize("strategy", STRATEGIES)
@given(seed=st.integers(min_value=0, max_value=9_999))
@example(seed=35_000)  # Original overspending case.
def test_budget_never_goes_negative(strategy: Strategy, seed: int) -> None:
    state = run_experiment(seed=seed, strategy=strategy)
    assert state.budget_cents >= 0


@pytest.mark.parametrize("strategy", STRATEGIES)
@given(seed=st.integers(min_value=0, max_value=9_999))
@example(seed=35_000)
def test_time_never_goes_negative(strategy: Strategy, seed: int) -> None:
    state = run_experiment(seed=seed, strategy=strategy)
    assert state.time_remaining >= 0


@pytest.mark.parametrize("strategy", STRATEGIES)
@given(seed=st.integers(min_value=0, max_value=9_999))
@example(seed=35_000)
def test_successes_never_exceed_attempts(strategy: Strategy, seed: int) -> None:
    state = run_experiment(seed=seed, strategy=strategy)
    assert state.total_jobs >= state.successful_jobs


@pytest.mark.parametrize("strategy", STRATEGIES)
@given(seed=st.integers(min_value=0, max_value=9_999))
@example(seed=35_000)
def test_simulation_is_reproducible(strategy: Strategy, seed: int) -> None:
    state1 = run_experiment(seed=seed, strategy=strategy)
    state2 = run_experiment(seed=seed, strategy=strategy)

    assert state1 == state2
