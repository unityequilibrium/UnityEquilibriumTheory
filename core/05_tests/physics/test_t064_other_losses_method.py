"""Method tests for the T064 script on made-up records (no frequency of its losses is used)."""

import hashlib
import importlib
import json

import numpy as np
import pytest

pytestmark = pytest.mark.physics

t64 = importlib.import_module("core.03_lanes.persistence.t064_other_losses")
t63 = t64.t63


def test_the_rate_is_the_law_of_t063():
    rng = np.random.default_rng(1)
    E, D = rng.uniform(120, 370, 25), rng.uniform(300, 1100, 25)
    store = 1000 * E                                                          # MW s at 50 Hz, paying D for a moment
    f = 50 * np.sqrt((store - D * 1e-3) / store)
    assert np.allclose((50 - f) / 1e-3, t64.rate(E, D), rtol=1e-5)


def test_hour_is_found_from_a_second_record():
    rng = np.random.default_rng(2)
    f = 50 + np.cumsum(rng.normal(0, 0.003, 20000)) * 0.3
    for shift in (-3600, 0, 3600):
        own = f[3600 - shift:3600 - shift + 9001]                            # the table shows at row k what happened shift seconds before
        other = {s: float(np.round(f[7200 + s] + rng.normal(0, 0.003), 3)) for s in range(0, 1800, 15)}
        assert t64.hour_of(own, other) == shift
        spoiled = {**other, 15: 0.0, 300: 0.0}
        assert t64.hour_of(own, spoiled) == shift
    assert t64.hour_of(own, {k: v + 0.2 for k, v in other.items()}) is None
    assert t64.hour_of(np.full(9001, 50.0), dict.fromkeys(range(0, 1800, 15), 50.0)) is None
    assert t64.hour_of(own, dict(list(other.items())[:20])) is None


def test_clock_keeps_losses_and_drops_the_rest():
    rng = np.random.default_rng(3)
    for clock in (0, 120, 240):
        f = 50 + rng.normal(0, 0.002, 1200)
        k = t64.BEFORE + t64.LATE + clock
        f[k:] -= np.minimum(0.1 * np.arange(1200 - k), 0.4)
        assert t64.on_the_clock(f, clock)
        assert not t64.on_the_clock(f, clock + 90) and not t64.on_the_clock(f, clock - 90)
        assert not t64.on_the_clock([None, *f[1:]], clock) and not t64.on_the_clock([], clock)


def test_verdicts():
    rng = np.random.default_rng(4)
    ev = t64.registered(t64.LOSSES_ID)["events"]
    E, D = np.array([e["energy_gws"] for e in ev]), np.array([e["lost_mw"] for e in ev])
    n, r, z = len(E), t64.rate(E, D), np.exp(0.15 * rng.permutation(np.linspace(-1.5, 1.5, len(E))))
    assert t64.judge(E, D, 0.9 * r * z, n)["verdict"] == "PASS"
    assert t64.judge(E, D, 0.65 * r * z, n)["verdict"] == "PASS"
    assert t64.judge(E, D, 0.47 * r * z, n)["verdict"] == "INCONCLUSIVE"
    assert t64.judge(E, D, 1.25 * r * z, n)["verdict"] == "INCONCLUSIVE"
    assert t64.judge(E, D, 0.35 * r * z, n)["verdict"] == "FAIL"
    assert t64.judge(E, D, 1.5 * r * z, n)["verdict"] == "FAIL"
    for other in (t64.rate(230, D), t64.rate(E, 850), np.full(n, 0.09)):
        assert t64.judge(E, D, 0.75 * other * z, n)["verdict"] == "FAIL"
    assert t64.judge(E, D, 0.9 * r * z, n + 8)["verdict"] == "INCONCLUSIVE"
    assert t64.judge(E[:19], D[:19], 0.9 * (r * z)[:19], 19)["verdict"] == "INCONCLUSIVE"


def test_no_loss_was_used_before():
    new, old = (t64.registered(i)["events"] for i in (t64.LOSSES_ID, t63.LOSSES_ID))
    hours = {e["last_full_utc"][:13] for e in old}
    assert len(new) == 29 and not hours & {e["last_full_utc"][:13] for e in new}
    assert all(300 <= e["lost_mw"] <= 1500 and e["energy_gws"] > 0 and 0 <= e["clock_s"] <= 300 for e in new)
    raw = (t63.DATA / "gb_cable_losses_other.json").read_bytes()
    entries = json.loads((t63.ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))["entries"]
    assert hashlib.sha256(raw).hexdigest() == next(e for e in entries if e["data_id"] == t64.LOSSES_ID)["sha256"]


def test_nothing_runs_before_the_approval(monkeypatch):
    if json.loads(t64.CARD.read_text(encoding="utf-8"))["status"] != "APPROVED":
        for args in (["x"], ["x", "--fetch"]):
            monkeypatch.setattr("sys.argv", args)
            with pytest.raises(SystemExit):
                t64.main()
