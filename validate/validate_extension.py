"""Independent validator for results/extension-run-1, written from PROTOCOL.md and arXiv 2402.07712v2 only.

Usage: python validate/validate_extension.py [run_dir] [out_json]
The output file must not exist yet.
"""
import copy
import gzip
import hashlib
import json
import math
import os
import sys

import numpy as np

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

# PROTOCOL.md: Data, Methods, Evaluation cohort, Analysis plan.
D, T0, T_DOWN, SIGMA, SIGMA0, N = 300, 600, 1000, 0.1, 0.2, 10
SEEDS = list(range(100, 120))
DEV_SEEDS = set(range(0, 3)) | set(range(10, 18))
SCHEDULES = {
    "constant": [T0] * N,
    "growing": [T0 * m for m in range(1, N + 1)],
    "equal_budget": [3300] * N,
}
ARMS = tuple(SCHEDULES)
BOOT_SEED, BOOT_REPS = 20261201, 10000


def sha256(path):
    with open(path, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def predicted(schedule):
    # Lemma A.1 with Sigma = I and lambda = 0: E||w_hat - w0||^2 = sigma^2 d/(T-d-1) + sum_m sigma0^2 d/(T_m-d-1).
    return SIGMA**2 * D / (T_DOWN - D - 1) + sum(SIGMA0**2 * D / (t - D - 1) for t in schedule)


def harmonic_growing():
    # Remark after Theorem 4.1: sigma^2 d/(T-d-1) + sigma0^2 phi0 H_n with phi0 = d/T0.
    return SIGMA**2 * D / (T_DOWN - D - 1) + SIGMA0**2 * (D / T0) * sum(1 / m for m in range(1, N + 1))


def bootstrap_ci(g, e):
    # Percentile bootstrap of the log ratio of means, arms resampled independently.
    rng = np.random.default_rng(BOOT_SEED)
    ig = rng.integers(0, len(g), size=(BOOT_REPS, len(g)))
    ie = rng.integers(0, len(e), size=(BOOT_REPS, len(e)))
    logr = np.log(g[ig].mean(axis=1)) - np.log(e[ie].mean(axis=1))
    lo, hi = np.percentile(logr, [2.5, 97.5])
    return math.exp(lo), math.exp(hi)


def verdict(lo, hi):
    if lo > 1.25:
        return "supported"
    if lo >= 0.9 and hi <= 1.1:
        return "tie"
    if hi < 1.0:
        return "contradicted"
    return "inconclusive"


def close(a, b, rel):
    return abs(a - b) <= rel * max(abs(a), abs(b), 1e-300)


def check(rows, progress, summary):
    """Return (checks, recomputed). Every check is (name, ok, detail)."""
    out = []

    def add(name, ok, detail=""):
        out.append({"name": name, "ok": bool(ok), "detail": detail})

    seeds = [r.get("seed") for r in rows]
    add("cohort is seeds 100 to 119 in order", seeds == SEEDS, f"{len(seeds)} rows")
    add("no development seed in cohort", not (set(seeds) & DEV_SEEDS), "")
    add("every row has exactly seed plus 3 arms", all(set(r) == {"seed", *ARMS} for r in rows), "")
    vals_ok = all(isinstance(r.get(a), float) and math.isfinite(r[a]) and r[a] > 0 for r in rows for a in ARMS)
    add("every arm value is a finite positive float", vals_ok, "")
    if not (vals_ok and seeds == SEEDS):
        return out, {}

    prog = [{k: v for k, v in p.items() if k != "t"} for p in progress]
    add("progress.jsonl rows equal per_seed.json rows", prog == rows, f"{len(prog)} progress rows")

    g = np.array([r["growing"] for r in rows])
    e = np.array([r["equal_budget"] for r in rows])
    ratio = float(g.mean() / e.mean())
    lo, hi = bootstrap_ci(g, e)
    v = verdict(lo, hi)
    rec = {"primary_endpoint": ratio, "ci95": [lo, hi], "verdict": v, "n_seeds": len(rows),
           "half_width_log": (math.log(hi) - math.log(lo)) / 2, "arms": {}}

    add("n_seeds", summary.get("n_seeds") == len(rows), f"{summary.get('n_seeds')} vs {len(rows)}")
    add("primary endpoint R recomputed (rel 1e-12)", close(summary.get("ratio", float("nan")), ratio, 1e-12),
        f"reported {summary.get('ratio')}, recomputed {ratio}")
    rep_ci = summary.get("ci95", [float("nan")] * 2)
    add("ci95 recomputed (rel 1e-9, same bootstrap seed)", close(rep_ci[0], lo, 1e-9) and close(rep_ci[1], hi, 1e-9),
        f"reported {rep_ci}, recomputed {[lo, hi]}")
    add("half_width_log", close(summary.get("half_width_log", float("nan")), rec["half_width_log"], 1e-9), "")
    add("verdict recomputed from protocol rule", summary.get("verdict") == v, f"reported {summary.get('verdict')}, recomputed {v}")

    for a in ARMS:
        x = np.array([r[a] for r in rows])
        p = predicted(SCHEDULES[a])
        m, sd = float(x.mean()), float(x.std(ddof=1))
        rec["arms"][a] = {"mean": m, "sd": sd, "predicted": p, "mean_over_predicted": m / p,
                          "within_10pct": abs(m / p - 1) <= 0.10}
        ra = summary.get("arms", {}).get(a, {})
        add(f"{a}: mean (rel 1e-12)", close(ra.get("mean", float("nan")), m, 1e-12), f"{ra.get('mean')} vs {m}")
        add(f"{a}: sd (rel 1e-9)", close(ra.get("sd", float("nan")), sd, 1e-9), "")
        add(f"{a}: Lemma A.1 prediction (rel 1e-12)", close(ra.get("predicted", float("nan")), p, 1e-12), f"{ra.get('predicted')} vs {p}")
        add(f"{a}: mechanism flag", ra.get("mechanism_within_10pct") == rec["arms"][a]["within_10pct"], f"mean/pred {m / p:.4f}")

    add("growing and equal_budget share total budget 33,000",
        sum(SCHEDULES["growing"]) == sum(SCHEDULES["equal_budget"]) == 33000, "")
    add("ratio identity: R equals growing mean over equal_budget mean in summary",
        close(summary["arms"]["growing"]["mean"] / summary["arms"]["equal_budget"]["mean"], summary["ratio"], 1e-12), "")
    h = harmonic_growing()
    rec["secondary_harmonic_approx_growing"] = h
    add("secondary harmonic approximation (rel 1e-12)", close(summary.get("secondary_harmonic_approx_growing", float("nan")), h, 1e-12), f"{h}")
    rec["predicted_ratio"] = predicted(SCHEDULES["growing"]) / predicted(SCHEDULES["equal_budget"])
    return out, rec


def passed(checks):
    return bool(checks) and all(c["ok"] for c in checks)


def corruptions(rows, progress, summary):
    tests = []

    def run(name, r, p, s):
        c, _ = check(r, p, s)
        tests.append({"name": name, "rejected": not passed(c), "failed_checks": [x["name"] for x in c if not x["ok"]]})

    r = copy.deepcopy(rows); r[0], r[1] = r[1], r[0]
    run("reorder: swap first two per-seed rows", r, progress, summary)
    p = copy.deepcopy(progress); p[3], p[4] = p[4], p[3]
    run("reorder: swap two progress records", rows, p, summary)
    r = copy.deepcopy(rows); r[5]["growing"] *= 1.001
    run("score change: one growing value up 0.1%", r, progress, summary)
    s = copy.deepcopy(summary); s["ratio"] = round(s["ratio"], 3)
    run("score change: reported R rounded to 3 places", rows, progress, s)
    s = copy.deepcopy(summary); s["arms"]["constant"]["mean"] *= 0.99
    run("score change: constant arm mean down 1%", rows, progress, s)
    r = copy.deepcopy(rows); r[-1]["seed"] = 5
    run("membership change: seed 119 replaced by dev seed 5", r, progress, summary)
    r = copy.deepcopy(rows)[:-1]
    run("membership change: drop seed 119", r, progress[:-1], summary)
    r = copy.deepcopy(rows); r.append(dict(r[0]))
    run("membership change: duplicate seed 100", r, progress, summary)
    r = copy.deepcopy(rows)
    for row in r:
        row["growing"], row["equal_budget"] = row["equal_budget"], row["growing"]
    run("label flip: swap growing and equal_budget in every row", r, progress, summary)
    s = copy.deepcopy(summary); s["verdict"] = "inconclusive"
    run("label flip: verdict changed", rows, progress, s)
    return tests


def main(run_dir, out_path):
    run_dir = os.path.join(PKG, run_dir)
    files = {name: os.path.join(run_dir, name) for name in ("per_seed.json", "progress.jsonl", "summary.json")}
    rows = json.load(open(files["per_seed.json"]))
    progress = [json.loads(line) for line in open(files["progress.jsonl"]) if line.strip()]
    summary = json.load(open(files["summary.json"]))
    checks, rec = check(rows, progress, summary)

    freeze = json.load(open(os.path.join(PKG, "results", "freeze.json")))
    bad = [f for f, h in freeze["files"].items() if sha256(os.path.join(PKG, f)) != h]
    checks.append({"name": "sealed files unchanged since freeze", "ok": not bad, "detail": f"{len(freeze['files'])} files, changed: {bad}"})
    receipt = os.path.join(PKG, "results", "receipts", os.path.basename(run_dir) + ".json.gz")
    try:
        with gzip.open(receipt) as f:
            json.load(f)
        ok = True
    except (OSError, ValueError):
        ok = False
    checks.append({"name": "run receipt present and readable", "ok": ok, "detail": os.path.relpath(receipt, PKG)})

    tests = corruptions(rows, progress, summary)
    result = {
        "validator": "validate/validate_extension.py",
        "label": "separately implemented local validation",
        "inputs": {os.path.relpath(p, PKG): sha256(p) for p in files.values()},
        "passed": passed(checks) and all(t["rejected"] for t in tests),
        "checks": checks,
        "corruption_tests": tests,
        "recomputed": rec,
    }
    with open(os.path.join(PKG, out_path), "x") as f:
        json.dump(result, f, indent=1)
    print(f"passed={result['passed']} checks={sum(c['ok'] for c in checks)}/{len(checks)} "
          f"corruptions rejected={sum(t['rejected'] for t in tests)}/{len(tests)} R={rec.get('primary_endpoint')}")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "results/extension-run-1",
         sys.argv[2] if len(sys.argv) > 2 else "results/extension-validation.json")
