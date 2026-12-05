"""Sealed extension runner: growing versus equal-split generator budget at n = 10 (PROTOCOL.md)."""
import json
import math
import os
import sys
import time

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
TOOLKIT = os.path.join(os.path.dirname(os.path.dirname(PKG)), "toolkit")
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, TOOLKIT)
import collapse as c  # noqa: E402
from prt import integrity  # noqa: E402

N_GEN = 10
EVAL_SEEDS = list(range(100, 120))
BOOT_SEED = 20261201
BOOT_REPS = 10000


def analyse(rows):
    g = np.array([r["growing"] for r in rows])
    e = np.array([r["equal_budget"] for r in rows])
    ratio = g.mean() / e.mean()
    rng = np.random.default_rng(BOOT_SEED)
    idx_g = rng.integers(0, len(g), (BOOT_REPS, len(g)))
    idx_e = rng.integers(0, len(e), (BOOT_REPS, len(e)))
    boot = np.log(g[idx_g].mean(1) / e[idx_e].mean(1))
    lo, hi = np.exp(np.percentile(boot, [2.5, 97.5]))
    if lo > 1.25:
        verdict = "supported"
    elif lo >= 0.9 and hi <= 1.1:
        verdict = "tie"
    elif hi < 1.0:
        verdict = "contradicted"
    else:
        verdict = "inconclusive"
    out = {"n_seeds": len(rows), "ratio": float(ratio), "ci95": [float(lo), float(hi)],
           "half_width_log": float((math.log(hi) - math.log(lo)) / 2), "verdict": verdict, "arms": {}}
    for name, sched in c.schedules(N_GEN).items():
        vals = np.array([r[name] for r in rows])
        pred = c.predicted_error(c.D, c.T, c.SIGMA, c.SIGMA0, sched)
        out["arms"][name] = {"mean": float(vals.mean()), "sd": float(vals.std(ddof=1)), "predicted": pred,
                             "mean_over_predicted": float(vals.mean() / pred),
                             "mechanism_within_10pct": bool(abs(vals.mean() / pred - 1) <= 0.10)}
    harm = c.SIGMA**2 * c.D / (c.T - c.D - 1) + c.SIGMA0**2 * (c.D / c.T0) * sum(1 / m for m in range(1, N_GEN + 1))
    out["secondary_harmonic_approx_growing"] = harm
    return out


def main(run_name):
    problems = integrity.check_seal(PKG)
    if problems:
        sys.exit(f"seal check failed: {problems}")
    run_dir = os.path.join(PKG, "results", run_name)
    os.makedirs(run_dir, exist_ok=False)
    progress = os.path.join(run_dir, "progress.jsonl")
    rows = []
    for seed in EVAL_SEEDS:
        row = {"seed": seed}
        for name, sched in c.schedules(N_GEN).items():
            row[name] = c.one_repeat(seed, sched)
        rows.append(row)
        integrity.append_progress(progress, {"t": time.strftime("%Y-%m-%dT%H:%M:%S%z"), **row})
    with integrity.open_new(os.path.join(run_dir, "per_seed.json")) as f:
        json.dump(rows, f, indent=1)
    summary = analyse(rows)
    with integrity.open_new(os.path.join(run_dir, "summary.json")) as f:
        json.dump(summary, f, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "extension-run-1")
