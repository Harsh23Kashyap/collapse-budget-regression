"""Discriminating-power check on development seeds: per-repeat spread of the three schedules at n = 10."""
import json
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
PKG = os.path.dirname(HERE)
sys.path.insert(0, os.path.join(PKG, "src"))
import collapse as c  # noqa: E402

DEV_SEEDS = list(range(10, 18))
N_GEN = 10
HALF_WIDTH_LOG = 0.05


def main(out):
    res = {}
    for name, sched in c.schedules(N_GEN).items():
        errs = [c.one_repeat(s, sched) for s in DEV_SEEDS]
        m = sum(errs) / len(errs)
        sd = math.sqrt(sum((e - m) ** 2 for e in errs) / (len(errs) - 1))
        res[name] = {"schedule_total": sum(sched), "errors": errs, "mean": m, "cv": sd / m,
                     "predicted": c.predicted_error(c.D, c.T, c.SIGMA, c.SIGMA0, sched)}
    se1 = math.sqrt(res["growing"]["cv"] ** 2 + res["equal_budget"]["cv"] ** 2)
    n_needed = math.ceil((1.96 * se1 / HALF_WIDTH_LOG) ** 2)
    summary = {"dev_seeds": DEV_SEEDS, "arms": res, "log_ratio_se_one_repeat": se1,
               "repeats_for_half_width_0.05": n_needed,
               "dev_ratio_growing_over_equal": res["growing"]["mean"] / res["equal_budget"]["mean"]}
    with open(out, "x") as f:
        json.dump(summary, f, indent=1)
    print(json.dumps({k: v for k, v in summary.items() if k != "arms"}, indent=1))
    for k, v in res.items():
        print(k, round(v["mean"], 5), "pred", round(v["predicted"], 5), "cv", round(v["cv"], 4), "budget", v["schedule_total"])


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else os.path.join(PKG, "results", "dev", "power_check.json"))
