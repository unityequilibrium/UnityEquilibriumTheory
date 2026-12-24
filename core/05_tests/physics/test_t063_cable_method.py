"""Method tests for the T063 script on made-up records (no measured frequency is used)."""

import datetime as dt
import hashlib
import importlib
import json

import numpy as np
import pytest
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics

t63 = importlib.import_module("core.03_lanes.persistence.t063_cable_losses")


def test_law_is_the_energy_account_of_the_machines():
    """Second route: E (f/f0)^2 is the store and pays the deficit."""
    rng = np.random.default_rng(1)
    for _ in range(25):
        E, D = rng.uniform(100, 350), rng.uniform(500, 1500)
        s = solve_ivp(lambda _, F: [-D], (0, 1e-2), [1000 * E], rtol=1e-12, atol=1e-9)
        f = 50 * np.sqrt(s.y[0][-1] / (1000 * E))
        assert (50 - f) / 1e-2 == pytest.approx(t63.rate(E, D), rel=1e-4)


def test_rate_is_read_from_a_record():
    rng = np.random.default_rng(2)
    for E, D in ((130, 1000), (300, 700), (180, 1400)):
        got = np.mean([t63.seen_rate(t63.second_by_second(E, D, rng, 0.0, 0.0)) for _ in range(20)])
        assert 0 <= got - t63.rate(E, D) < 0.008                              # taking the steepest second lifts a noisy record by about 0.006
        slower = np.mean([t63.seen_rate(t63.second_by_second(E, D, rng, 4000.0)) for _ in range(20)])
        assert slower < 0.9 * got                                             # help that comes within the second hides a part of the fall


def test_a_spike_is_not_the_loss_and_a_gap_is_not_used():
    f = np.full(1200, 50.0)
    f[600:] -= np.minimum(np.arange(600) * 0.15, 0.6)
    f[200] = 49.7
    assert t63.seen_rate(f) == pytest.approx(0.15, rel=1e-9)
    assert t63.seen_rate(f, 2) == pytest.approx(0.15, rel=1e-9)
    assert np.isnan(t63.seen_rate([None, *f[1:]])) and np.isnan(t63.seen_rate(f[:-1])) and np.isnan(t63.seen_rate([]))


def test_verdicts():
    rng = np.random.default_rng(3)
    E, D = np.exp(rng.uniform(np.log(110), np.log(320), 48)), rng.uniform(650, 1400, 48)
    r, noise = t63.rate(E, D), np.exp(rng.normal(0, 0.15, 48))
    assert t63.judge(E, D, r * noise)["verdict"] == "PASS"
    assert t63.judge(E, D, 0.8 * r * noise)["verdict"] == "PASS"
    assert t63.judge(E, D, 0.4 * r * noise)["verdict"] == "FAIL"
    assert t63.judge(E, D, 0.6 * r * noise)["verdict"] == "INCONCLUSIVE"
    assert t63.judge(E, D, t63.rate(180, D) * noise)["verdict"] == "FAIL"
    assert t63.judge(E, D, t63.rate(E, 950) * noise)["verdict"] == "FAIL"
    assert t63.judge(E, D, 0.13 * noise)["verdict"] == "FAIL"
    assert t63.judge(E[:29], D[:29], (r * noise)[:29])["verdict"] == "INCONCLUSIVE"


def test_losses_come_from_the_registered_list_and_rows_from_the_calendar():
    ev = t63.registered(t63.LOSSES_ID)["events"]
    assert len(ev) == 48 and all(e["lost_mw"] >= 520 and e["energy_gws"] > 0 for e in ev)
    assert t63.row_of(dt.datetime(2024, 3, 31, 23, 59, 59)) == 31 * 86400 - 1
    raw = (t63.DATA / "gb_cable_losses.json").read_bytes()
    entries = json.loads((t63.ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))["entries"]
    assert hashlib.sha256(raw).hexdigest() == next(e for e in entries if e["data_id"] == t63.LOSSES_ID)["sha256"]


def test_nothing_runs_before_the_approval(monkeypatch):
    if json.loads(t63.CARD.read_text(encoding="utf-8"))["status"] != "APPROVED":
        for args in (["x"], ["x", "--fetch"]):
            monkeypatch.setattr("sys.argv", args)
            with pytest.raises(SystemExit):
                t63.main()
