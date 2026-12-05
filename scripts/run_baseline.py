"""Baseline: Figure 1 setting (d=300, T0=600, T=1000), constant schedule, n in {0,1,3,10}, development seeds only."""
import json
import os
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import collapse as c  # noqa: E402

DEV_SEEDS = [0, 1, 2]
GENERATIONS = [0, 1, 3, 10]
LAMBDAS = [0.0, 1e-3]


def main(out):
    rows = []
    for lam in LAMBDAS:
        for n in GENERATIONS:
            sched = [c.T0] * n
            errs = [c.one_repeat(1_000_000 * (n + 1) + s, sched, lam=lam) for s in DEV_SEEDS]
            rows.append({"lambda": lam, "n": n, "seeds": DEV_SEEDS, "errors": errs,
                         "mean": sum(errs) / len(errs),
                         "predicted_lambda0": c.predicted_error(c.D, c.T, c.SIGMA, c.SIGMA0, sched)})
    with open(out, "x") as f:
        json.dump({"script": "scripts/run_baseline.py", "finished": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "rows": rows}, f, indent=1)
    for r in rows:
        print(f"lambda={r['lambda']:g} n={r['n']:2d} mean={r['mean']:.5f} predicted={r['predicted_lambda0']:.5f} ratio={r['mean'] / r['predicted_lambda0']:.3f}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "baseline", "baseline.json"))
