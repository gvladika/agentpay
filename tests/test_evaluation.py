from hypothesis import given, strategies as st
import pytest

from agentpay.evaluation import compare_strategies
from agentpay.simulation import (
    SimulationState,
)

job_counts = st.integers(min_value=0, max_value=100)

result_pairs = st.lists(
    st.tuples(job_counts, job_counts),
    min_size=2,
)


@given(result_pairs)
def test_rates_sum_to_one(pairs: list[tuple[int, int]]):
    candidate = [make_state(a) for a, _ in pairs]
    baseline = [make_state(b) for _, b in pairs]
    metrics = compare_strategies(candidate, baseline)
    assert metrics.win_rate + metrics.tie_rate + metrics.loss_rate == pytest.approx(1.0)


@given(result_pairs)
def test_swapping_strategies(pairs: list[tuple[int, int]]):
    candidate = [make_state(a) for a, _ in pairs]
    baseline = [make_state(b) for _, b in pairs]
    metrics_1 = compare_strategies(candidate, baseline)
    metrics_2 = compare_strategies(baseline, candidate)
    assert metrics_1.win_rate == metrics_2.loss_rate
    assert metrics_1.tie_rate == metrics_2.tie_rate
    assert metrics_1.loss_rate == metrics_2.win_rate
    assert metrics_1.standard_error == metrics_2.standard_error
    assert metrics_1.mean_difference == -metrics_2.mean_difference
    assert metrics_1.std_difference == metrics_2.std_difference
    assert metrics_1.ci_lower == -metrics_2.ci_upper
    assert metrics_1.ci_upper == -metrics_2.ci_lower


@given(result_pairs)
def test_identical_results(pairs: list[tuple[int, int]]):
    candidate = [make_state(a) for a, _ in pairs]
    baseline = [make_state(a) for a, _ in pairs]
    metrics = compare_strategies(candidate, baseline)
    assert metrics.win_rate == 0
    assert metrics.tie_rate == 1.0
    assert metrics.loss_rate == 0
    assert metrics.mean_difference == 0
    assert metrics.std_difference == 0
    assert metrics.standard_error == 0
    assert metrics.ci_lower == 0
    assert metrics.ci_upper == 0


@given(result_pairs)
def test_confidence_interval_contains_mean(pairs: list[tuple[int, int]]):
    candidate = [make_state(a) for a, _ in pairs]
    baseline = [make_state(b) for _, b in pairs]
    metrics = compare_strategies(candidate, baseline)
    assert (
        metrics.ci_lower <= metrics.mean_difference
        and metrics.mean_difference <= metrics.ci_upper
    )


@given(result_pairs)
def test_rates_are_bounded(pairs: list[tuple[int, int]]):
    candidate = [make_state(a) for a, _ in pairs]
    baseline = [make_state(b) for _, b in pairs]
    metrics = compare_strategies(candidate, baseline)
    assert metrics.win_rate >= 0 and metrics.win_rate <= 1.0
    assert metrics.tie_rate >= 0 and metrics.tie_rate <= 1.0
    assert metrics.loss_rate >= 0 and metrics.loss_rate <= 1.0


def make_state(successful_jobs: int) -> SimulationState:
    return SimulationState(
        budget_cents=1000,
        time_remaining=5,
        total_jobs=100,
        successful_jobs=successful_jobs,
    )


def test_comparison_known_example():
    candidate = [make_state(n) for n in (75, 80, 70, 71)]
    baseline = [make_state(n) for n in (72, 78, 70, 73)]

    metrics = compare_strategies(candidate, baseline)

    # Candidate minus baseline gives [3, 2, 0, -2], with sample variance 59/12.
    assert metrics.mean_difference == 0.75
    assert metrics.std_difference == pytest.approx(2.217356)
    assert metrics.standard_error == pytest.approx(1.108678)
    assert metrics.ci_lower == pytest.approx(-1.423009)
    assert metrics.ci_upper == pytest.approx(2.923009)
    assert metrics.win_rate == 0.50
    assert metrics.tie_rate == 0.25
    assert metrics.loss_rate == 0.25
