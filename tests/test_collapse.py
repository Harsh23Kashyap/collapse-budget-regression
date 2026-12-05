import json
import os
import subprocess
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "src"))
sys.path.insert(0, os.path.join(PKG, "scripts"))
import collapse as c  # noqa: E402


def test_schedules_match_budget():
    s = c.schedules(10)
    assert sum(s["growing"]) == sum(s["equal_budget"]) == 33000
    assert s["constant"] == [600] * 10


def test_predicted_values():
    s = c.schedules(10)
    assert c.predicted_error(300, 1000, 0.1, 0.2, []) == pytest.approx(0.00429, abs=1e-5)
    assert c.predicted_error(300, 1000, 0.1, 0.2, s["growing"]) == pytest.approx(0.08978, abs=1e-5)
    assert c.predicted_error(300, 1000, 0.1, 0.2, s["equal_budget"]) == pytest.approx(0.04431, abs=1e-5)


def test_ols_exact_without_noise():
    rng = np.random.default_rng(0)
    w0 = c.unit_w0(20, rng)
    assert c.fake_chain(w0, [50, 50], 0.0, rng) == pytest.approx(w0)


def test_small_scale_matches_formula():
    errs = [c.one_repeat(s, [60] * 3, d=20, n_train=80) for s in range(200)]
    pred = c.predicted_error(20, 80, 0.1, 0.2, [60] * 3)
    assert np.mean(errs) == pytest.approx(pred, rel=0.1)


def test_analyse_verdicts():
    import run_extension as rx
    rows = [{"seed": i, "growing": 0.09 + 1e-4 * i, "equal_budget": 0.045 + 1e-4 * i, "constant": 0.4} for i in range(20)]
    assert rx.analyse(rows)["verdict"] == "supported"
    rows = [{"seed": i, "growing": 0.045 + 1e-4 * i, "equal_budget": 0.045 + 1e-4 * i, "constant": 0.4} for i in range(20)]
    assert rx.analyse(rows)["verdict"] == "tie"


def test_runner_refuses_without_valid_seal(tmp_path):
    seal = os.path.join(PKG, "results", "freeze.json")
    if os.path.exists(seal):
        with open(seal) as f:
            record = json.load(f)
        assert "scripts/run_extension.py" in record["files"]
        return
    r = subprocess.run([sys.executable, os.path.join(PKG, "scripts", "run_extension.py"), "should-not-exist"],
                       capture_output=True, text=True)
    assert r.returncode != 0
    assert not os.path.exists(os.path.join(PKG, "results", "should-not-exist"))
