"""Compare every field in dist/data.json back to claims.json and results/. Exit 1 on any difference."""
import hashlib
import json
import os
import sys

PKG = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
DIST = os.path.join(os.path.dirname(__file__), "..", "dist", "data.json")


def main():
    data = json.load(open(DIST))
    claims = {c["id"]: c for c in json.load(open(os.path.join(PKG, "claims.json")))["claims"]}
    problems = []
    for c in data["claims"]:
        src = claims.get(c["id"])
        if not src:
            problems.append(f"claim {c['id']} not in claims.json")
        elif src["text"] != c["text"] or src["display_values"] != c["display_values"]:
            problems.append(f"claim {c['id']} differs from claims.json")
    run = os.path.join(PKG, "results", "extension-run-1")
    summary = json.load(open(os.path.join(run, "summary.json")))
    for k, v in data["summary"].items():
        if summary.get(k) != v:
            problems.append(f"summary.{k} differs from results/extension-run-1/summary.json")
    if data["per_seed"] != json.load(open(os.path.join(run, "per_seed.json"))):
        problems.append("per_seed differs from results/extension-run-1/per_seed.json")
    if len(data["per_seed"]) != summary["n_seeds"]:
        problems.append("per_seed count differs from n_seeds")
    sched = data["schedules"]
    if sum(sched["growing"]) != sum(sched["equal_budget"]) or sched["growing"][0] != 600 or sched["constant"] != [600] * 10:
        problems.append("schedules differ from PROTOCOL.md")
    body = {k: v for k, v in data.items() if k != "data_sha256"}
    if hashlib.sha256(json.dumps(body, sort_keys=True).encode()).hexdigest() != data["data_sha256"]:
        problems.append("data_sha256 does not match the projected body")
    for p in problems:
        print("FAIL", p)
    print("projection check", "FAIL" if problems else "PASS")
    sys.exit(1 if problems else 0)


if __name__ == "__main__":
    main()
