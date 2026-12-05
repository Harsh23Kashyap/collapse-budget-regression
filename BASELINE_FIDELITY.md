# Baseline fidelity

Sections Reported, Ours and Tolerance were written on 2026-12-01 before the baseline ran. Verdict was added after.

## Reported

- Source: Dohmatob, Feng, Kempe, "Model Collapse Demystified: The Case of Regression", arXiv 2402.07712v2, Figure 1 (left panel, T = 1000) and Theorem 4.1 (Section 4.1), with the finite-sample form in Lemma A.1.
- Setting: Sigma = I, d = 300, T0 = 600, sigma = 0.1, sigma0 = 0.2, generations n in {0, 1, 3, 10}, 10 repeats.
- Values: the paper prints no table. Theorem 4.1 gives 0.0043, 0.0443, 0.1243 and 0.4043 for n = 0, 1, 3, 10 at T = 1000 (asymptotic form). Lemma A.1 gives 0.00429, 0.04443, 0.12455 and 0.40562. Figure 1 shows, read by eye, about 4e-3, 0.04, 0.12 and 0.4 at small lambda.
- Ordering: test error rises with n, by about 0.04 per generation.
- No code, logs, outputs or checkpoints are released, so this is a smallest-baseline run, not a released-output replay.

## Ours

- Separate numpy implementation from the paper's equations (src/collapse.py). Evidence label: separately implemented local validation.
- Development slice only: 3 seeds per cell (the paper uses 10 repeats).
- lambda = 0 (the theorem's case) and lambda = 1e-3 (the value in the Figure 1 right panel). The left panel's lambda sweep is not run.
- E_test is computed exactly as ||w_pred - w0||^2, which equals the paper's definition for Sigma = I; the paper estimates it on 100,000 test points.
- w0 is a random unit vector (the paper does not state w0). OLS error does not depend on w0.
- Fresh design matrices are drawn in every generation, as in the proof of Theorem 4.1.

## Tolerance

- For lambda = 0: the 3-seed mean in each n cell lies within 15% of the Lemma A.1 value.
- For lambda = 1e-3: within 20% of the same value (the theorem does not cover lambda > 0; at lambda = 1e-3 the shift should be small).
- Ordering: the means strictly increase with n in both lambda settings.
- Anything outside these bounds counts as a discrepancy and is investigated before any extension design.

## Verdict

Within tolerance. Run 2026-12-01, scripts/run_baseline.py, 3 development seeds per cell, 7.1 s wall time, receipt results/receipts/baseline.json.gz, output results/baseline/baseline.json.

| lambda | n | mean of 3 seeds | Lemma A.1 | mean / prediction |
|---|---|---|---|---|
| 0 | 0 | 0.00443 | 0.00429 | 1.033 |
| 0 | 1 | 0.04549 | 0.04443 | 1.024 |
| 0 | 3 | 0.11073 | 0.12469 | 0.888 |
| 0 | 10 | 0.42416 | 0.40563 | 1.046 |
| 1e-3 | 0 | 0.00441 | 0.00429 | 1.027 |
| 1e-3 | 1 | 0.04538 | 0.04443 | 1.021 |
| 1e-3 | 3 | 0.11035 | 0.12469 | 0.885 |
| 1e-3 | 10 | 0.42304 | 0.40563 | 1.043 |

- 8 of 8 cells are inside the stated bound (15% for lambda = 0, 20% for lambda = 1e-3). The largest gap is n = 3 at 11.2% and 11.5% below the prediction, on 3 seeds.
- Ordering holds in both lambda settings: the means rise with n.
- Correction to the Reported section: my hand arithmetic there gave 0.12455 and 0.40562 for n = 3 and n = 10; the code gives 0.12469 and 0.40563 (0.00429 plus n times 0.04013). The tolerance check used the code values. The section text is left as written before the run.
- The baseline ran directly, not through prt heavy: it took 7 s of CPU, below the standard's few-minutes threshold, and the heavy queue held four long jobs from other work at the time.
