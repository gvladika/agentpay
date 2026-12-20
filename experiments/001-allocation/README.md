# Experiment 001 — Static vs dynamic allocation

## Research question

With $100, 100 minutes and immediate refunds for failures, how many more or fewer jobs does a buyer complete on average by adapting provider choice after each attempt instead of following a fixed schedule?

## Summary

Across 10,000 paired simulations, Dynamic completed **0.9675 more jobs per run** than Static on average (approximate 95% confidence interval from 0.9429 to 0.9921). Both policies started with $100 and 100 minutes. Dynamic adjusted its provider choice after each attempt and averaged 76.60 successful jobs, compared with 75.63 for the fixed schedule. Dynamic stopped early more often, but every early stop left exactly one minute unused. Static left 2.61 minutes on average when it stopped early. Dynamic also spent an extra $1.73 per run on providers. These estimates assume fixed prices and immediate refunds for failures.

## Predictions recorded before implementation, 2026-12-18

1. Dynamic allocation should produce the highest mean because it adapts to results.
2. The baseline strategies should have the lowest variance. The prediction leaves their relative order open.
3. The static allocation should average 76.8 successful jobs.

## Design

Each run starts with 10,000 cents and 100 minutes. One attempt takes one minute. A costs 100 cents and succeeds with probability 0.60. B costs 150 cents and succeeds with probability 0.95. Outcomes are independent. Require the full price upfront and refund failures immediately. Stop at the deadline or when the policy has no affordable action.

| Policy  | Rule                                                                                                                                      |
| ------- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| A only  | Use A exclusively.                                                                                                                        |
| B only  | Use B exclusively.                                                                                                                        |
| Static  | Schedule 52 A attempts followed by 48 B attempts. Stop if the scheduled provider is unaffordable.                                         |
| Dynamic | Prefer B when remaining cents divided by remaining minutes is at least 100. Otherwise prefer A. Fall back to A when only A is affordable. |

Use seeds 0 through 9,999. For each seed generate two independent streams, one per provider. Replay the same streams from the beginning for each policy, consuming one draw per attempt from the selected provider. Policies see past observations only.

## Analysis

The primary outcome is successful jobs per run. For each seed, we calculated the difference in successful jobs between Dynamic and Static. Positive differences favor Dynamic. With 10,000 seeds per policy, we ran 40,000 simulations and obtained 10,000 paired differences.

We used the sample mean and sample standard deviation of the paired differences to estimate an approximate 95% confidence interval for the mean advantage.

$$
D_i = X_{\mathrm{Dynamic},i} - X_{\mathrm{Static},i}
\qquad
\bar D \pm 1.96\,\frac{s_D}{\sqrt{10{,}000}}
$$

An early stop means at least one minute remains. Average unused time and budget include all runs, including those with zero remaining.

## Results

### Outcomes by policy

Mean, sample standard deviation (SD), P05 and P95 describe successful jobs per run. P05 and P95 are the 5th and 95th percentiles.

| Policy  |    Mean |     SD | P05 | P95 | Mean unused minutes | Mean unspent budget | Early stops |
| ------- | ------: | -----: | --: | --: | ------------------: | ------------------: | ----------: |
| A only  | 59.9170 | 4.8909 |  52 |  68 |              0.0000 |              $40.08 |       0.00% |
| B only  | 66.0000 | 0.0000 |  66 |  66 |             30.5181 |               $1.00 |     100.00% |
| Static  | 75.6344 | 2.6247 |  70 |  79 |              1.1836 |               $2.13 |      45.43% |
| Dynamic | 76.6019 | 2.0848 |  73 |  80 |              0.5164 |               $0.40 |      51.64% |

### Dynamic minus Static

| Mean difference (jobs) | Standard error (jobs) | Approximate 95% CI (jobs) | Dynamic wins |   Ties | Static wins |
| ---------------------: | --------------------: | ------------------------: | -----------: | -----: | ----------: |
|                +0.9675 |               0.01256 |          [0.9429, 0.9921] |       57.89% | 37.77% |       4.34% |

## Interpretation

### Predictions versus observations

1. **Dynamic had the highest mean.** It averaged 76.6019 successful jobs, ahead of Static at 75.6344. Dynamic adjusted its provider choice as the remaining budget per minute changed. The experiment ranks the four policies tested and leaves open whether another policy could do better.
2. **The two baselines had opposite results for variability.** B only had the lowest observed standard deviation (0), while A only had the highest (4.8909). Every B-only run reached the budget limit of 66 successes. An unusually long sequence of failures could still prevent B from reaching 66 before the deadline. A only could always afford all 100 attempts, so its successful job count follows a binomial distribution with a theoretical standard deviation of $\sqrt{100 \times 0.6 \times 0.4} \approx 4.899$, close to the observed value.
3. **Static fell short of the predicted 76.8 successes.** The prediction assumed that the buyer could make all 100 scheduled attempts. In 45.43% of runs, the buyer could no longer afford B before the deadline.

### The fixed schedule

Let $x$ and $y$ denote scheduled attempts with A and B. Immediate refunds bring the expected cost per attempt to 60 cents for A and 142.5 cents for B. To fill 100 minutes while keeping expected spending within 10,000 cents, we required

$$
x+y=100, \qquad 60x+142.5y \le 10{,}000.
$$

B has the higher success probability, so we chose the largest feasible integer value of $y$. Substituting $x=100-y$ gives $y \le 48.48\ldots$, yielding 52 attempts with A and 48 with B. If the buyer could always execute that schedule, expected spending would be $99.60 and expected successes would be

$$
52 \times 0.60 + 48 \times 0.95 = 76.8.
$$

Consider an extreme run in which all 52 A attempts succeed. The buyer has $48 and 48 minutes left. If the next 32 B attempts also succeed, the buyer completes 84 jobs and exhausts the budget with 16 minutes left. The schedule loses 16 opportunities to attempt B. Conversely, when A succeeds less often than expected, the fixed schedule allows at most 48 B attempts even if money remains.

### Early stops and resource use

Dynamic stopped early more frequently than Static (51.64% versus 45.43%). To measure how early, we divided each policy's mean unused minutes across all runs by its early-stop rate. Runs that reached the deadline contributed zero unused minutes.

| Policy | Mean unused minutes across all runs | Early-stop rate | Mean unused minutes when stopping early |
|---|---:|---:|---:|
| Static | 1.1836 | 45.43% | 2.6053 |
| Dynamic | 0.5164 | 51.64% | 1.0000 |

Every early stop leaves at least one whole minute. Dynamic's conditional mean of exactly one minute means every early stop occurred with one minute left. Static's longer interruptions explain why it left more time unused overall.

### Practical significance

Over 1,000 comparable runs, the estimated gain is 967.5 additional successful jobs. Using the unrounded budget figures, Dynamic spent an average of $1.7339 more per run on providers.

Suppose Dynamic also costs an extra $0.30 per run in computation, paid separately from the provider budget. Assuming equal revenue per successful job and identical other costs, the estimated break-even revenue per job is

$$
\frac{1.7339 + 0.30}{0.9675} \approx 2.10222 \text{ dollars}.
$$

At $2 per successful job, Static would earn about $0.10 more per run. At $3, Dynamic would earn about $0.87 more. The simulation measured provider spending and completed jobs. The computational cost and revenue figures are hypothetical.

## Limitations

**Fixed prices.** Static reserves B for the final 48 minutes. If B becomes cheaper late in the run, Static could benefit more from the discount than Dynamic, which may have already paid higher prices for B.

**Immediate refunds.** Delayed refunds would temporarily reduce available funds. Dynamic responds to the current balance, but its decision rule has no information about pending refunds or their settlement times. It could favor A just before a refund restores enough spending capacity to use B.

**Statistical uncertainty.** The confidence interval estimates how precisely the 10,000 paired runs measure the mean difference under the specified model. It captures sampling variation in simulated successes and failures. It excludes uncertainty about real provider reliability, prices, settlement behavior and implementation errors.

## Conclusion and next experiment

Under the tested conditions, adapting provider choice increased average throughput by 0.9675 successful jobs per run compared with the fixed schedule.

For the next experiment, vary B's price over time and give both policies the same price schedule. Keep A's price, the budget, deadline, success probabilities, refund rules, decision rules and paired seeds fixed. Specify the price schedule before running the experiment. The prediction is that Dynamic will still complete more jobs on average, measured by a positive mean paired difference.

## Reproduction

From the repository root, run the following command. It overwrites [results.json](results.json) with the aggregate results shown above at full precision.

```sh
uv run --frozen python -m experiments.001-allocation.run
```

See the [experiment runner](run.py), [simulation engine](../../agentpay/simulation.py) and [evaluation functions](../../agentpay/evaluation.py).
