# Claims

Every sentence and number meant for the site or the email, with its evidence. claims.json holds the same list in machine form.

| id | claim | label | evidence |
|---|---|---|---|
| C1 | At the same total synthetic budget of 33,000 samples over 10 generations, the growing schedule T_m = 600 m gives a downstream test error 2.018 times that of an equal split T_m = 3,300, over 20 of 20 evaluation seeds. | actual local execution | results/extension-run-1/summary.json (ratio, n_seeds) |
| C2 | The 95% bootstrap interval for the ratio is 1.921 to 2.125, above the sealed support threshold of 1.25, so the verdict is supported. | actual local execution | results/extension-run-1/summary.json (ci95, verdict); PROTOCOL.md |
| C3 | The ratio predicted term by term from Lemma A.1 was 2.03, inside the interval. | separately implemented local validation | results/extension-validation.json (recomputed.predicted_ratio 2.0265); PROTOCOL.md |
| C4 | Equal split (control): mean test error 0.04428 against a Lemma A.1 prediction of 0.04431, ratio 0.999, SD 0.00342. | actual local execution | results/extension-run-1/summary.json (arms.equal_budget) |
| C5 | Growing schedule: mean test error 0.08937 against a prediction of 0.08978, ratio 0.995, SD 0.00800. | actual local execution | results/extension-run-1/summary.json (arms.growing) |
| C6 | Constant schedule T_m = 600 (total 6,000): mean test error 0.40977 against a prediction of 0.40563, ratio 1.010, SD 0.03073. | actual local execution | results/extension-run-1/summary.json (arms.constant) |
| C7 | All 3 of 3 arms are within the sealed 10% mechanism bound of their Lemma A.1 predictions. | actual local execution | results/extension-run-1/summary.json (arms) |
| C8 | The baseline reproduced Theorem 4.1 at the Figure 1 setting in 8 of 8 cells on 3 development seeds per cell; the largest gap was n = 3, 11.5% below Lemma A.1. | separately implemented local validation | BASELINE_FIDELITY.md; results/baseline/baseline.json |
| C9 | A separately written validator recomputed the result and passed 27 of 27 checks, and rejected 10 of 10 planted corruptions. | separately implemented local validation | results/extension-validation.json |
| C10 | A clean rerun in the same locked environment matched 73 of 73 compared values bitwise, including all 60 per-seed values. | clean rerun | results/rerun.json |
| C11 | The Remark's harmonic-sum approximation for the growing schedule gives 0.06287, 30% below the measured 0.08937; it drops the 1 / (1 - phi0) factor, which is 2 at phi0 = 0.5. | actual local execution | results/extension-run-1/summary.json (secondary_harmonic_approx_growing) |
| C12 | Setting: d = 300, T0 = 600, T = 1000, n = 10, lambda = 0, sigma = 0.1, sigma0 = 0.2, isotropic Gaussian inputs. | locally frozen | PROTOCOL.md; results/freeze.json |

Not claimed: anything about ridge, non-isotropic inputs, kernels, other n, or other numpy builds. The paper is arXiv 2402.07712v2 by Dohmatob, Feng and Kempe; no code from the authors was used.
