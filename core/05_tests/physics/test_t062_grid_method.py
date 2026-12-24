"""Method tests for the T062 script on made-up regions (no measured separation is used)."""

import hashlib
import importlib
import json

import numpy as np
import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics

t62 = importlib.import_module("core.03_lanes.persistence.t062_grid_separations")


def run_down(E, D, f1, t):
    """Second route: the energy of the turning machines pays the deficit, E (f/f0)^2 = store."""
    s = solve_ivp(lambda _, F: [-D], (0, t[-1]), [E * (f1 / 50) ** 2], t_eval=t, rtol=1e-11, atol=1e-9)
    return 50 * np.sqrt(s.y[0] / E)


def test_law_is_the_energy_account_of_the_machines():
    rng = np.random.default_rng(1)
    for _ in range(25):
        E, D, f1 = rng.uniform(2500, 14000), rng.uniform(300, 1000), rng.uniform(49.2, 50.0)
        T = t62.time_to(E, D, f1, 48.0)
        assert run_down(E, D, f1, np.array([0.0, T]))[-1] == pytest.approx(48.0, abs=1e-6)
        t = np.array([0.0, 1e-3])
        assert -np.diff(run_down(E, D, 50.0, t))[0] / 1e-3 == pytest.approx(t62.rate(E, D), rel=1e-4)


def test_the_store_law_of_the_theory_gives_the_same_time():
    """Result 5 of paper 1: t = F/(P - S - K), with the store counted from the floor."""
    E, D, f1, f2 = 6000.0, 700.0, 49.8, 47.0
    F = E * ((f1 / 50) ** 2 - (f2 / 50) ** 2)
    assert t62.time_to(E, D, f1, f2) == pytest.approx(F / ((1500 + D) - 1500 - 0), rel=1e-12)


def test_reading_window_and_slope():
    t = np.round(np.arange(0, 0.9, 0.1), 1)
    for E, D, f1 in ((3000, 850, 49.6), (12000, 600, 49.7)):
        f = run_down(E, D, f1, t)
        assert t62.seen_rate(t, f) == pytest.approx(t62.rate(E, D), rel=0.05)
        shed = f.copy()
        shed[t > 0.5] = 50.0                                                  # what happens later must not matter
        assert t62.seen_rate(t, shed) == pytest.approx(t62.seen_rate(t, f), rel=1e-12)
    assert np.isnan(t62.seen_rate([0, 0.1], [49.9, 49.8]))


def test_verdicts():
    E, D = np.array([3000, 11000, 9000, 12000.0]), np.array([850, 600, 700, 500.0])
    r = t62.rate(E, D)
    assert t62.judge(E, D, r)["verdict"] == "PASS"
    assert t62.judge(E, D, r * np.array([1.2, 0.8, 1.15, 0.9]))["verdict"] == "PASS"
    assert t62.judge(E, D, r * 2.1)["verdict"] == "FAIL"
    assert t62.judge(E, D, r * 0.6)["verdict"] == "INCONCLUSIVE"
    assert t62.judge(E, D, np.full(4, r.mean()))["verdict"] != "PASS"
    got = t62.judge(E, D, 3 * D / 700)["rms_ln"]
    assert got["store_does_not_matter"] < 1e-12 < got["law"]


def test_card_is_locked_until_approved():
    card = json.loads(t62.CARD.read_text(encoding="utf-8"))
    if card["status"] != "APPROVED":
        with pytest.raises(SystemExit):
            t62.main()


def test_request_record_is_the_registered_one():
    raw = (t62.ROOT / "docs/data/external/grid/sa_separations/sa_separations_request.json").read_bytes()
    entries = json.loads((t62.ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))["entries"]
    e = next(e for e in entries if e["data_id"] == "AEMO_SA_SEPARATIONS_REQUEST")
    assert hashlib.sha256(raw).hexdigest() == e["sha256"]
