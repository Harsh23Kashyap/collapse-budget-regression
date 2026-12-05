# scripts

- run_baseline.py: Theorem 4.1 at the Figure 1 setting (8 cells, 3 seeds each). Argument: output JSON path.
- power_check.py: development seeds 10 to 17, used to set the 20-seed cohort. Argument: output JSON path.
- run_extension.py: the sealed extension (growing, equal split, constant; seeds 100 to 119). Argument: a new run name under results/. Checks the seal first and refuses to overwrite.

Run from the package folder with environment/.venv/bin/python.
