"""Check a seed-bench export against the shipped data and the package results. Exit 0 if it matches, 1 otherwise.

Usage (from the package folder): python3 website/tools/check_export.py <export.json>
"""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
ARMS = ("constant", "growing", "equal_budget")


def load(rel):
    with open(os.path.join(PKG, rel)) as f:
        return json.load(f)


def main(path):
    exp = json.load(open(path))
    problems = []
    data_path = "website/dist/data.json" if os.path.exists(os.path.join(PKG, "website/dist/data.json")) else "website/public/data.json"
    data = load(data_path)
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append(f"{data_path} does not match its own data_sha256")
    for key in ("schema", "package_version", "data_sha256", "claim_ids", "exported_at", "case", "compare"):
        if key not in exp:
            problems.append(f"missing {key}")
    if problems:
        return report(problems)
    if exp["data_sha256"] != data["data_sha256"] or exp["package_version"] != data["package_version"]:
        problems.append("provenance does not match the shipped data")
    claim_ids = {c["id"] for c in load("claims.json")["claims"]}
    problems += [f"unknown claim id {c}" for c in exp["claim_ids"] if c not in claim_ids]
    seeds = {r["seed"]: r for r in load("results/extension-run-1/per_seed.json")}
    summary = load("results/extension-run-1/summary.json")

    def check_row(row, label):
        if row.get("kind") == "seed":
            src = seeds.get(row.get("seed"))
            if src is None:
                problems.append(f"{label}: seed {row.get('seed')} is not an evaluation seed")
                return
            want = {a: src[a] for a in ARMS}
        elif row.get("kind") == "mean":
            want = {a: summary["arms"][a]["mean"] for a in ARMS}
        else:
            problems.append(f"{label}: kind must be seed or mean")
            return
        for a in ARMS:
            if row.get(a) != want[a]:
                problems.append(f"{label}: {a} differs from results/extension-run-1")
        ratio = want["growing"] / want["equal_budget"]
        if abs(row.get("ratio_growing_to_equal", -1) - ratio) > 1e-12 * ratio:
            problems.append(f"{label}: ratio_growing_to_equal is not growing / equal_budget")

    check_row(exp["case"], "case")
    check_row(exp["compare"], "compare")
    if exp["case"].get("kind") != "seed":
        problems.append("case must be one evaluation seed")
    return report(problems)


def report(problems):
    for p in problems:
        print("FAIL", p)
    print("export check", "FAIL" if problems else "PASS")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
