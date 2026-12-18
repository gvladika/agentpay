"""Start by modeling one buyer, two providers and one minute of activity."""

from dataclasses import dataclass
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
    total_jobs: int = 0
    successful_jobs: int = 0
    time_spent: int = 0


def experiment(seed: int) -> None:
    rng_a = random.Random(f"{seed}:A")
    rng_b = random.Random(f"{seed}:B")

    sp1 = ServiceProvider("A", 100, 0.6, 1)
    sp2 = ServiceProvider("B", 150, 0.95, 1)

    simulation_state = SimulationState(10_000)

    for _ in range(10):
        simulate_turn(simulation_state, sp1, rng_a)
        simulate_turn(simulation_state, sp2, rng_b)
    print(simulation_state)


def simulate_turn(
    state: SimulationState, provider: ServiceProvider, rng: random.Random
) -> None:
    if state.budget_cents < provider.price_cents:
        raise ValueError("Not enough funds")
    job_success = rng.random() < provider.p_success
    state.time_spent += provider.exec_time
    state.total_jobs += 1
    if job_success:
        state.successful_jobs += 1
        state.budget_cents -= provider.price_cents


if __name__ == "__main__":
    experiment(100)
