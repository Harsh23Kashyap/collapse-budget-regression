# Model collapse in regression: growing versus equal synthetic budgets

This study builds on "Model Collapse Demystified: The Case of Regression" by Dohmatob, Feng and Kempe (arXiv 2402.07712v2, NeurIPS 2024). The paper releases no code, so this repository reimplements its Theorem 4.1 setting in numpy, checks it against the paper, and runs one extension.

- [Live study and interactive explorer](https://harsh23kashyap.github.io/collapse-budget-regression/)
- [GitHub repository](https://github.com/Harsh23Kashyap/collapse-budget-regression)

## Question

The paper's Remark after Theorem 4.1 suggests growing the generator data each generation (T_m = T0 m) to slow collapse. At the same total synthetic budget, is that schedule better than splitting the budget equally?

## Finding

At 33,000 synthetic samples over n = 10 generations (d = 300, T0 = 600, T = 1000, lambda = 0), the growing schedule T_m = 600 m gives a test error 2.018 times that of the equal split T_m = 3,300, over 20 of 20 evaluation seeds (95% bootstrap interval 1.921 to 2.125). The control, the equal split, measured 0.04428 against a Lemma A.1 prediction of 0.04431. The protocol was sealed before the run and its verdict is supported. The constant schedule used only 6,000 samples and had a test error of 0.40977. When both schedules used 33,000 samples, the equal split had the lower error.

What failed: the Remark's harmonic approximation for the growing arm gives 0.06287, 30% below the measured 0.08937.

## What was reproduced, extended and measured

- Reproduced: Theorem 4.1 at the Figure 1 setting, 8 of 8 cells within tolerance (lambda in {0, 1e-3}, n in {0, 1, 3, 10}, 3 seeds per cell). Largest gap: n = 3, 11.5% below Lemma A.1.
- Extended: the budget comparison above, three arms (growing, equal split, constant), 20 seeds each.
- Checked: a separately written validator (27 of 27 checks, 10 of 10 planted corruptions rejected) and a clean rerun (73 of 73 values bitwise equal).
- The site (website/) lets a reader pick any of the 20 seeds, compare it with another seed or the 20-seed mean, step through the 10 generations, and export the comparison as JSON.

## Install and run

Needs uv 0.11 or later, Python 3, and Node with npm for the site.

```
cd environment && uv sync --frozen && cd ..
environment/.venv/bin/python -m pytest -q tests
environment/.venv/bin/python -B validate/validate_extension.py results/extension-run-1 "$(mktemp -d)/validation.json"
environment/.venv/bin/python scripts/run_extension.py extension-rerun-2
cd website && npm ci && npm run build && npm run check && npm run preview
```

The extension runner refuses to overwrite an existing run folder and checks the seal in results/freeze.json, which needs the prt toolkit beside the projects folder. Preview binds 127.0.0.1.

## Evidence labels

- Primary result: actual local execution.
- Baseline and validator: separately implemented local validation.
- Second run: clean rerun.
- Site: locally QA checked (39 of 39 checks).
- Hosting: awaiting deployment.

## Limits

- One setting only: d = 300, T0 = 600, T = 1000, n = 10, lambda = 0, isotropic Gaussian inputs, OLS. Ridge, non-isotropic spectra and other n did not run in the extension.
- Test error is computed exactly as the squared distance to w0, which equals the paper's definition for identity covariance.
- w0 is a random unit vector; the paper does not state it.
- The baseline used 3 seeds per cell against the paper's 10 repeats.
- No literature search for prior work on budget allocation across generations.

## Licenses and credits

Our code is MIT licensed (LICENSE). The paper belongs to its authors and is cited, not copied. See THIRD_PARTY_NOTICES.md and DATA_AND_LICENSES.md.

Harsh Kashyap conducted this independent study. It has no affiliation with or endorsement from the paper’s authors or New York University.
