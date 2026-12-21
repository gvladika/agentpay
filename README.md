# AgentPay

AgentPay is a Python simulator for studying how autonomous agents spend a limited budget on services that can fail. It lets you replay the same provider outcomes under different purchasing rules and compare how many jobs each rule completes, how much it spends, and how often it runs out of time or money.

The first experiment uses four rule-based policies as benchmarks for future AI agents. Everything runs locally with simulated funds. No API keys, wallets, or payment accounts are required.

## Experiment 001 · Static vs dynamic allocation

**With $100 and 100 minutes, when should a buyer pay more for reliability?**

Provider A charges $1 per attempt and succeeds 60% of the time. Provider B charges $1.50 and succeeds 95% of the time. Each attempt takes one minute. The buyer must have the full price available upfront and receives an immediate refund on failure.

| Policy | Purchasing rule | Mean jobs completed | Mean budget left |
| --- | --- | ---: | ---: |
| A only | Always choose A | 59.92 | $40.08 |
| B only | Always choose B | 66.00 | $1.00 |
| Static | Schedule 52 attempts with A, then 48 with B | 75.63 | $2.13 |
| Dynamic | Choose B when affordable and at least $1 remains per minute, otherwise choose A | 76.60 | $0.40 |

Across 10,000 matched runs, **Dynamic completed 0.9675 more jobs per run** than Static on average (approximate 95% confidence interval of 0.9429 to 0.9921). It also spent $1.73 more per run. At those averages, each additional completion cost about **$1.79** in provider payments.

[Read the experiment report](experiments/001-allocation/README.md) for the original predictions, paired analysis, and limitations, or [inspect the full results](experiments/001-allocation/results.json).

## Reproduce the results

Use Python 3.11 or newer and [uv](https://docs.astral.sh/uv/).

```sh
git clone https://github.com/gvladika/agentpay.git
cd agentpay
uv run --frozen python -m experiments.001-allocation.run
```

The runner evaluates four policies on seeds 0 through 9,999, prints the aggregate metrics, and overwrites `experiments/001-allocation/results.json`. To compare your run with the recorded results, run the following command. An empty diff means the files match.

```sh
git diff -- experiments/001-allocation/results.json
```

## Explore the code

- [Simulation engine](agentpay/simulation.py) tracks time and money, draws outcomes from separate random streams for each provider, and implements the four policies.
- [Evaluation](agentpay/evaluation.py) calculates summary statistics and compares policies on matching seeds.
- [Experiment runner](experiments/001-allocation/run.py) selects policies, runs the simulations, and writes the report data.

Run the tests and type checker from the repository root.

```sh
uv run --frozen pytest -q
uv run --frozen pyright
```

## Open questions

How much purchasing power does a buyer lose while waiting for refunds? How quickly can it learn provider reliability from its own purchases? When would an AI agent earn enough from better decisions to cover its inference costs?

See the [research questions](docs/research-questions.md) for proposed experiments.
