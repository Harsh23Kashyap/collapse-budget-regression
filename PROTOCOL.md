# Protocol: budget allocation across generations of synthetic regression data

## Status at registration

UNRUN; locally frozen on 2026-12-01 by `prt seal`. Nothing in the evaluation cohort has been run. The development slice (seeds 0 to 2 per cell for the baseline, 10 to 17 for the power check) was used before the seal; see results/exposure-ledger.md.

## Question

In the setting of Theorem 4.1 of Dohmatob, Feng, Kempe (arXiv 2402.07712v2), the Remark after the theorem says that growing the label faker's sample size as T_m = m T0 keeps collapse at bay. At the same total number of synthetic samples, does the growing schedule do better or worse than splitting the budget equally across generations?

## Hypothesis

At n = 10 generations the growing schedule's downstream test error is about 2.0 times the equal-split error (predicted 0.08978 against 0.04431, ratio 2.03). Mechanism: each generation adds sigma0^2 d / (T_m - d - 1), a convex function of T_m, so for a fixed sum of T_m the total is smallest at equal T_m.

## Data

Synthetic only. Inputs x ~ N(0, I_300), w0 a random unit vector, labels from the previous generation's model plus N(0, sigma0^2) noise with sigma0 = 0.2; downstream labels add N(0, sigma^2) noise with sigma = 0.1. Fresh inputs in every generation. All draws come from numpy default_rng(seed).

## Evaluation cohort

Seeds 100 to 119 (20 seeds), fixed now. Each seed runs all three schedules. Development seeds (listed in the ledger) are excluded. Cohort size: the power check on 8 development seeds gave a one-repeat log-ratio standard error of 0.095, so 14 seeds reach a 95% half-width of 0.05 on the log ratio. The SD came from only 8 seeds; allowing for an SD 20% larger than estimated gives 1.2^2 x 14 = 20.2, so the cohort is 20 seeds.

## Methods

- src/collapse.py: OLS chain over a schedule of generator sizes, then OLS (lambda = 0) on T = 1000 samples from the last generation. E_test = ||w_pred - w0||^2, exact for Sigma = I.
- Arms at n = 10, d = 300, T0 = 600:
  - growing: T_m = 600 m for m = 1 to 10 (total 33,000), the Remark's schedule.
  - equal_budget: T_m = 3,300 for every m (total 33,000).
  - constant: T_m = 600 (total 6,000), the paper's Figure 1 schedule, kept as a reference.
- Runner: scripts/run_extension.py, run as `cd toolkit && python3 -m prt heavy -- <venv python> <pkg>/scripts/run_extension.py extension-run-1`. It checks the seal first and refuses to write into an existing run directory.

## Control

equal_budget: the same total synthetic budget as the growing schedule, the same model, the same n, so only the allocation differs. This is the strongest equally informed comparison, since both arms see exactly as many synthetic samples.

## Primary endpoint

R = mean E_test(growing) / mean E_test(equal_budget) over the 20 seeds. Numerical target: R near 2.03; supported if the 95% interval lies above 1.25.

## Analysis plan

- Independent unit: one seed (one full chain plus downstream fit per arm). Arms share w0 within a seed but use different draw sequences, and the bootstrap treats them as independent, which can only widen the interval. No clustering.
- Method: ratio of means with a percentile bootstrap of the log ratio, arms resampled independently, 10,000 resamples, bootstrap seed 20261201.
- Minimum detectable effect: with a planned half-width of 0.05 on the log scale, a ratio of about 1.1 or more is distinguishable from 1.
- Discordant-pair floor: not applicable; the endpoint is continuous and unpaired.
- Equivalence margin for a tie: 95% interval inside 0.9 to 1.1.
- Outcomes: supported if the lower bound exceeds 1.25; tie as above; contradicted if the upper bound is below 1.0; anything else is inconclusive.
- Mechanism check: each arm's mean E_test within 10% of its term-by-term Lemma A.1 prediction.

## Secondary measures

- constant arm mean against its prediction 0.40563, a repeat of the baseline at n = 10 on fresh seeds.
- The Remark's harmonic approximation for the growing schedule, sigma^2 d / (T - d - 1) + sigma0^2 phi0 (1 + 1/2 + ... + 1/10) = 0.0629, against the measured growing mean, to size the error from dropping the 1 / (1 - phi0) factor.
- Wall time of the run.

## Costs

About 40 s of CPU on one core, estimated from the power check (24 chains in 15.4 s). No downloads, no GPU, under 1 MB of output.

## Rerun tolerance

A clean rerun with the same seeds must reproduce R and every arm mean to 6 significant figures (same numpy build). On a different numpy build or CPU, R within 1% and the verdict unchanged.

## Failure handling

A crash or a failed seal check leaves its directory and log in place. A fix goes into AMENDMENT-1.md with the reason, and the rerun uses a new run directory (extension-run-2). Evaluation seeds are never swapped after a result is seen.

## Validation scope

Separately implemented local validation of a term-by-term extension of Theorem 4.1, at one setting (d = 300, T0 = 600, T = 1000, n = 10, lambda = 0, isotropic Gaussian design). It says nothing about ridge, non-isotropic spectra, kernels or other n.

## Unrun

- The extension itself (scripts/run_extension.py on seeds 100 to 119).
- The Figure 1 lambda sweep and the T sweep (right panel); only lambda in {0, 1e-3} at T = 1000 ran in the baseline.
- A literature search for prior work on budget allocation across generations (quick depth).
