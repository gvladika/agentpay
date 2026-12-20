from dataclasses import dataclass
import math
import statistics

from agentpay.simulation import SimulationState, Strategy, run_experiment


@dataclass
class StrategyMetrics:
    mean_successful_jobs: float
    std_successful_jobs: float
    p05_successful_jobs: float
    p95_successful_jobs: float
    mean_remaining_budget_cents: float
    mean_remaining_time: float
    early_termination_rate: float


@dataclass
class ComparisonMetrics:
    mean_difference: float
    std_difference: float
    standard_error: float
    ci_lower: float
    ci_upper: float
    win_rate: float
    tie_rate: float
    loss_rate: float


def calculate_metrics(
    results: list[SimulationState],
) -> StrategyMetrics:
    successful_jobs = [x.successful_jobs for x in results]
    q20 = statistics.quantiles(successful_jobs, n=20)
    early_terminations = sum(1 for x in results if x.time_remaining > 0)
    return StrategyMetrics(
        mean_successful_jobs=statistics.mean(successful_jobs),
        std_successful_jobs=statistics.stdev(
            successful_jobs,
        ),
        p05_successful_jobs=q20[0],
        p95_successful_jobs=q20[18],
        mean_remaining_budget_cents=statistics.mean([x.budget_cents for x in results]),
        mean_remaining_time=statistics.mean([x.time_remaining for x in results]),
        early_termination_rate=early_terminations / len(results),
    )


def compare_strategies(
    candidate: list[SimulationState],
    baseline: list[SimulationState],
) -> ComparisonMetrics:
    diffs = [
        cand.successful_jobs - base.successful_jobs
        for cand, base in zip(candidate, baseline, strict=True)
    ]

    mean_difference = statistics.mean(diffs)
    std_difference = statistics.stdev(diffs)
    standard_error = std_difference / math.sqrt(len(candidate))
    ci_lower = mean_difference - 1.96 * standard_error
    ci_upper = mean_difference + 1.96 * standard_error
    win_rate = sum(1 for d in diffs if d > 0) / len(diffs)
    tie_rate = sum(1 for d in diffs if d == 0) / len(diffs)
    loss_rate = sum(1 for d in diffs if d < 0) / len(diffs)

    return ComparisonMetrics(
        mean_difference=mean_difference,
        std_difference=std_difference,
        standard_error=standard_error,
        ci_lower=ci_lower,
        ci_upper=ci_upper,
        win_rate=win_rate,
        tie_rate=tie_rate,
        loss_rate=loss_rate,
    )


def evaluate_strategy(
    strategy: Strategy,
    num_simulations: int,
) -> list[SimulationState]:
    result = []
    for i in range(num_simulations):
        result.append(run_experiment(seed=i, strategy=strategy))
    return result
