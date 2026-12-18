# Experiment 001 — Static vs dynamic allocation

## Predictions recorded before implementation, 2026-12-18

1. Dynamic allocation should produce the highest mean because it adapts to results.
2. The baseline strategies should have the lowest variance. The prediction leaves their relative order open.
3. The static allocation should average 76.8 successful jobs.

## Design

Each run starts with 10,000 cents and 100 minutes. One attempt takes one minute. A costs 100 cents and succeeds with probability 0.60. B costs 150 cents and succeeds with probability 0.95. Outcomes are independent. Require the full price upfront and refund failures immediately. Stop at the deadline or when the policy has no affordable action.

| Policy | Rule |
|---|---|
| A only | Use A exclusively. |
| B only | Use B exclusively. |
| Static | Schedule 52 A attempts followed by 48 B attempts. Stop if the scheduled provider is unaffordable. |
| Dynamic | Prefer B when remaining cents divided by remaining minutes is at least 100. Otherwise prefer A. Fall back to A when only A is affordable. |

Use seeds 0 through 9,999. For each seed generate two independent streams, one per provider. Replay the same streams from the beginning for each policy, consuming one draw per attempt from the selected provider. Policies see past observations only.

Report mean, standard deviation, 5th and 95th percentiles of successful jobs, mean unused minutes and mean remaining cents. Compare dynamic and static successes within each seed. Record how often the static schedule terminates early.

## First implementation exercise

In agentpay/simulation.py, model a provider and the state of a single run. Walk through one success and one refunded failure using explicit outcomes. Keep provider choice and random sampling outside this first exercise.
