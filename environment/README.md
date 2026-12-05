# Environment

Needs uv (0.11 or later) and nothing else. uv fetches CPython 3.13 if it is missing.

```
cd environment
uv sync --frozen
.venv/bin/python -m pytest -q ../tests
```

Scripts run from the package root with environment/.venv/bin/python, for example `environment/.venv/bin/python scripts/run_baseline.py results/baseline/new.json`. Every output path must not exist yet; the scripts refuse to overwrite. The extension runner also needs the toolkit's prt module next to the projects folder and a valid seal in results/freeze.json.
