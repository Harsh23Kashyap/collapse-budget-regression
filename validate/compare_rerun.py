"""Compare a clean rerun directory with the original run under the PROTOCOL.md rerun tolerance.

Usage: python validate/compare_rerun.py <orig_dir> <rerun_dir> <out_json> <command> <started> <finished>
Same numpy build, so R, every arm mean and every per-seed value must agree to 6 significant figures.
"""
import json
import os
import sys

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARMS = ("constant", "growing", "equal_budget")


def sig6(a, b):
    return f"{a:.5e}" == f"{b:.5e}"


def main(orig, rerun, out, command, started, finished):
    load = lambda d, f: json.load(open(os.path.join(PKG, d, f)))
    so, sr = load(orig, "summary.json"), load(rerun, "summary.json")
    po, pr = load(orig, "per_seed.json"), load(rerun, "per_seed.json")
    pairs = [("summary.ratio", so["ratio"], sr["ratio"]), ("summary.half_width_log", so["half_width_log"], sr["half_width_log"])]
    pairs += [(f"summary.ci95[{i}]", so["ci95"][i], sr["ci95"][i]) for i in range(2)]
    for a in ARMS:
        for k in ("mean", "sd", "predicted"):
            pairs.append((f"summary.arms.{a}.{k}", so["arms"][a][k], sr["arms"][a][k]))
    diffs = []
    if [r["seed"] for r in po] != [r["seed"] for r in pr]:
        diffs.append("per_seed seed lists differ")
    for ro, rr in zip(po, pr):
        for a in ARMS:
            pairs.append((f"per_seed[seed={ro['seed']}].{a}", ro[a], rr[a]))
    for name, a, b in pairs:
        if not sig6(a, b):
            diffs.append(f"{name}: {a} vs {b}")
    exact = sum(a == b for _, a, b in pairs)
    for k in ("verdict", "n_seeds"):
        if so[k] != sr[k]:
            diffs.append(f"summary.{k}: {so[k]} vs {sr[k]}")
    rec = {
        "label": "clean rerun",
        "environment": "same locked environment (environment/.venv from uv.lock, no rebuild); python -I -B with an empty pycache_prefix, so no bytecode was read or written and no user site or PYTHON* variables applied",
        "commands": [command],
        "started": started, "finished": finished,
        "original": orig, "rerun": rerun,
        "compared": ["summary.ratio", "summary.ci95", "summary.half_width_log", "summary.verdict", "summary.n_seeds",
                     "summary.arms.<arm>.mean|sd|predicted", "per_seed[*].<arm> (20 seeds x 3 arms)"],
        "excluded_fields": ["progress.jsonl timestamps", "wall time"],
        "tolerances": {"rule": "6 significant figures, same numpy build (PROTOCOL.md, Rerun tolerance)"},
        "values_compared": len(pairs), "values_bitwise_equal": exact,
        "matched": not diffs, "differences": diffs,
    }
    with open(os.path.join(PKG, out), "x") as f:
        json.dump(rec, f, indent=1)
    print(f"matched={rec['matched']} compared={len(pairs)} bitwise_equal={exact} differences={len(diffs)}")


if __name__ == "__main__":
    main(*sys.argv[1:7])
