from dataclasses import asdict
import json
from pathlib import Path

from agentpay.evaluation import (
    StrategyMetrics,
    calculate_metrics,
    compare_strategies,
    evaluate_strategy,
)
from agentpay.simulation import (
    SimulationState,
    always_a,
    always_b,
    dynamic_allocation,
    static_allocation,
)

STRATEGIES = [
    always_a,
    always_b,
    static_allocation,
    dynamic_allocation,
]

NUM_OF_SIMULATIONS = 10000


def main() -> None:
    print("Running 001-allocation experiment")

    outcomes: dict[str, list[SimulationState]] = {}
    metrics: dict[str, StrategyMetrics] = {}
    for s in STRATEGIES:
        outcome = evaluate_strategy(s, NUM_OF_SIMULATIONS)
        outcomes[s.__name__] = outcome
        metrics[s.__name__] = calculate_metrics(outcome)

    dynamic_vs_static = compare_strategies(
        outcomes["dynamic_allocation"], outcomes["static_allocation"]
    )

    simulation_results = {
        "num_simulations": NUM_OF_SIMULATIONS,
        "strategies": metrics,
        "comparisons": {
            "dynamic_vs_static": dynamic_vs_static,
        },
    }

    print(
        f"Finished simulating {NUM_OF_SIMULATIONS} runs. Results: {json.dumps(simulation_results, indent=2, default=asdict)}"
    )

    path = Path(__file__).resolve().parent / "results.json"
    with path.open("w", encoding="utf-8") as f:
        json.dump(simulation_results, f, indent=2, default=asdict)


if __name__ == "__main__":
    main()
