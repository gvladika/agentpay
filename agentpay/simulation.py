"""Start by modeling one buyer, two providers and one minute of activity."""

from collections.abc import Callable
from dataclasses import dataclass, field
import random


@dataclass(frozen=True)
class ServiceProvider:
    name: str
    price_cents: int
    p_success: float
    exec_time: int


@dataclass
class SimulationState:
    budget_cents: int
    time_remaining: int
    total_jobs: int = 0
    successful_jobs: int = 0
    target_rate: float = field(init=False)

    def __post_init__(self) -> None:
        if self.time_remaining <= 0:
            raise ValueError("time_remaining must be positive")
        self.target_rate = self.budget_cents / self.time_remaining


Strategy = Callable[
    [SimulationState, ServiceProvider, ServiceProvider],
    ServiceProvider | None,
]


def run_experiment(
    seed: int,
    strategy: Strategy,
) -> SimulationState:
    rng_a = random.Random(f"{seed}:A")
    rng_b = random.Random(f"{seed}:B")

    sp1 = ServiceProvider("A", 100, 0.6, 1)
    sp2 = ServiceProvider("B", 150, 0.95, 1)

    state = SimulationState(10_000, 100)
    while True:
        if not _resources_available(state, sp1, sp2):
            break

        provider = strategy(state, sp1, sp2)
        if provider is None:
            break
        if not _provider_available(state, provider):
            break

        simulate_turn(state, provider, rng_a if provider.name == "A" else rng_b)
    return state


def _resources_available(
    state: SimulationState, provider_a: ServiceProvider, provider_b: ServiceProvider
) -> bool:
    if (
        state.budget_cents < provider_a.price_cents
        and state.budget_cents < provider_b.price_cents
    ):
        return False
    if (
        state.time_remaining < provider_a.exec_time
        and state.time_remaining < provider_b.exec_time
    ):
        return False

    return True


def _provider_available(state: SimulationState, provider: ServiceProvider) -> bool:
    if state.budget_cents < provider.price_cents:
        return False
    if state.time_remaining < provider.exec_time:
        return False

    return True


def simulate_turn(
    state: SimulationState, provider: ServiceProvider, rng: random.Random
) -> bool:
    job_success = rng.random() < provider.p_success
    state.time_remaining -= provider.exec_time
    state.total_jobs += 1
    if job_success:
        state.successful_jobs += 1
        state.budget_cents -= provider.price_cents
    return True


def always_a(
    state: SimulationState, provider_a: ServiceProvider, provider_b: ServiceProvider
):
    return provider_a


def always_b(
    state: SimulationState, provider_a: ServiceProvider, provider_b: ServiceProvider
):
    return provider_b


def dynamic_allocation(
    state: SimulationState, provider_a: ServiceProvider, provider_b: ServiceProvider
):
    affordable_spending_rate = state.budget_cents / state.time_remaining
    if affordable_spending_rate >= state.target_rate:
        return (
            provider_b if state.budget_cents >= provider_b.price_cents else provider_a
        )
    return provider_a


def static_allocation(
    state: SimulationState, provider_a: ServiceProvider, provider_b: ServiceProvider
):
    if state.total_jobs < 52:
        return provider_a
    return provider_b


if __name__ == "__main__":
    preset_seed = 35000
    print("Always A:", run_experiment(seed=preset_seed, strategy=always_a))
    print("Always B:", run_experiment(seed=preset_seed, strategy=always_b))
    print("Static:", run_experiment(seed=preset_seed, strategy=static_allocation))
    print("Dynamic:", run_experiment(seed=preset_seed, strategy=dynamic_allocation))
