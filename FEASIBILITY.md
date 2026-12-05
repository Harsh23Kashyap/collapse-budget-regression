# Feasibility

Checked 2026-12-01 on the laptop (Apple silicon, macOS 26).

## Tools

- uv 0.11.31 (Homebrew), CPython 3.13.14 selected by uv for the environment.
- numpy 2.3.5, pytest 8.4.2, pinned in environment/pyproject.toml and locked in environment/uv.lock (8 packages resolved).

## Install commands used

```
cd environment
uv lock
uv sync
```

## Inputs

- No datasets and no third-party code. All data are drawn from N(0, I) inside the scripts with fixed numpy seeds.
- Paper: arXiv 2402.07712v2 PDF, sha256 65a22afc098be2d2a6080ce3a9eb9c9468f2e6bedee1b579100e713ab8b0edc7 (shared cache, see SOURCES.md).

## Preflight

- tests/: 6 of 6 passed (pytest, 2.3 s), including a d = 20 check that the simulated mean error is within 10% of the Lemma A.1 formula over 200 seeds.
- Baseline: 8 cells of 3 seeds in 7.1 s. Power check: 3 schedules of 8 seeds in 15.4 s.
- Expected extension cost: 20 seeds of 3 schedules, about 40 s from the power check timing (an estimate, not yet run).
