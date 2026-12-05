# Findings

Paper: Dohmatob, Feng, Kempe, "Model Collapse Demystified: The Case of Regression", arXiv 2402.07712v2 (NeurIPS 2024). No code is released, so everything here comes from a separate numpy implementation of Theorem 4.1 and Lemma A.1.

## Primary result

At the same total synthetic budget (33,000 samples over n = 10 generations, d = 300, T0 = 600, T = 1000, lambda = 0), the Remark's growing schedule T_m = 600 m gives a downstream test error 2.018 times that of an equal split T_m = 3,300. Over 20 of 20 evaluation seeds (100 to 119), the 95% bootstrap interval is 1.921 to 2.125. The protocol was sealed before the run and called the result supported if the lower bound exceeded 1.25, so the verdict is supported. The predicted ratio from Lemma A.1, term by term, was 2.03 (2.0265 unrounded), and it lies inside the interval. Label: actual local execution.

## Control beside it

- equal_budget (the control, same budget, same model, same n): mean test error 0.04428 against a Lemma A.1 prediction of 0.04431 (ratio 0.999), SD 0.00342 over 20 seeds.
- growing: mean 0.08937 against a prediction of 0.08978 (ratio 0.995), SD 0.00800 over 20 seeds.
- constant (T_m = 600, total 6,000, the paper's Figure 1 schedule, kept as a reference): mean 0.40977 against a prediction of 0.40563 (ratio 1.010), SD 0.03073 over 20 seeds.

All 3 of 3 arms are within the protocol's 10% mechanism bound. So the Remark's gain over the constant schedule comes from the larger budget (33,000 against 6,000 samples), not from growing the generator data. At a fixed budget, growing is about twice as bad as splitting evenly, as the convexity of d / (T_m - d - 1) predicts.

## Baseline

Before the extension, the baseline reproduced Theorem 4.1 at the Figure 1 setting: 8 of 8 cells (lambda in {0, 1e-3}, n in {0, 1, 3, 10}) were within tolerance on 3 development seeds per cell. The largest gap was n = 3, 11.5% below Lemma A.1. Label: separately implemented local validation.

## Checks

- A validator written separately from the producer code recomputed R = 2.018449762007614 and the interval, and passed 27 of 27 checks. It also rejected 10 of 10 planted corruptions. Label: separately implemented local validation.
- A clean rerun in the same locked environment matched 73 of 73 compared values bitwise (R, interval, arm statistics and all 60 per-seed values). Label: clean rerun.

## What failed

Nothing in the primary test failed. One secondary measure is off: the Remark's harmonic-sum approximation for the growing schedule gives 0.06287, which is 30% below the measured 0.08937. The approximation drops the 1 / (1 - phi0) factor, which is 2 at phi0 = 0.5. The Remark presents it as an approximation, so this is a measured gap at one setting, not an error in the theorem.

## Limits

- One setting only: d = 300, T0 = 600, T = 1000, n = 10, lambda = 0, isotropic Gaussian inputs, OLS label fakers. Nothing here covers ridge, non-isotropic spectra, kernels or other n.
- Test error is computed exactly as ||w_pred - w0||^2, which equals the paper's definition for Sigma = I. The paper estimates it on 100,000 test points.
- w0 is a random unit vector; the paper does not state w0. OLS error does not depend on it.
- The baseline used 3 seeds per cell, against the paper's 10 repeats.
- The bootstrap resamples arms independently, which ignores the shared w0 within a seed and can only widen the interval.

## Unrun

- The Figure 1 lambda sweep (left panel) and the T sweep (right panel). Only lambda in {0, 1e-3} at T = 1000 ran, in the baseline.
- A literature search for prior work on budget allocation across generations (not done at quick depth).
- A rerun on a different numpy build or CPU (protocol tolerance: R within 1%, verdict unchanged).
