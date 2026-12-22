"""Method tests for the T057 script on made-up cells (no measured battery value is used)."""

import importlib

import numpy as np
import pytest

pytestmark = pytest.mark.physics

t57 = importlib.import_module("core.03_lanes.persistence.t057_battery_rounds")
sr = importlib.import_module("core.03_lanes.persistence.uet_store_rounds")

UP_TO_1C = [(0.2, 0.2), (0.5, 0.5), (1.0, 1.0)]
WITH_2C = UP_TO_1C + [(2.0, 2.0)]


def cells(rate, paces, rng=None, noise=0.0, days=885, every=60):
    """Loss = rate(pace) * sqrt(t), mean of three cells with check-up noise (percent)."""
    t = np.arange(0.0, days, every)
    def one(c):
        e = 0 if rng is None else rng.normal(0, noise, (3, len(t))).mean(0)
        loss = rate(*c) * np.sqrt(t) + e
        return t, loss - loss[0]
    return one(()), {c: one(c) for c in paces}


def law_world(h0, a):
    """Damage adds as damage: loss^2 grows at h0 + a u (each part alone gives the square-root curves cells show)."""
    return lambda *c: 100 * np.sqrt(h0 + (a * t57.pace(*c) if c else 0.0))


def test_level_times_and_common_level():
    t = np.linspace(0, 900, 16)
    assert t57.time_to(6.0, t, 0.3 * np.sqrt(t)) == pytest.approx(400.0, rel=1e-9)
    assert t57.time_to(20.0, t, 0.3 * np.sqrt(t)) is None
    assert t57.common_level([(t, 0.31 * np.sqrt(t)), (t, 0.6 * np.sqrt(t))]) == 9.0


def test_cells_that_obey_the_law_give_q_one_and_the_right_wear():
    h0, a = 1.1e-5, 7e-6
    r = t57.judge(*cells(law_world(h0, a), WITH_2C))
    X = r["level_percent"] / 100
    assert r["verdict"] == "PASS" and all(p["q"] == pytest.approx(1, rel=1e-9) for p in r["points"].values())
    assert (r["h0_per_day"], r["wear_per_round"]) == pytest.approx((h0 / X**2, a / X**2), rel=1e-9)
    for c, p in r["points"].items():
        assert p["days_law"] == pytest.approx(sr.life(t57.pace(*c), h0 / X**2, a / X**2), rel=1e-9)


def test_forecast_from_the_published_fit():
    """What the field's constants say this test will find: close to the law up to 1C, far from it at 2C."""
    assert t57.field_rate() * np.sqrt(885) == pytest.approx(9.2, abs=0.05)
    slow = t57.judge(*cells(t57.field_rate, UP_TO_1C))
    assert slow["verdict"] == "PASS"
    assert [round(p["q"], 2) for p in slow["points"].values()] == pytest.approx([1.0, 1.10, 1.0], abs=0.011)
    fast = t57.judge(*cells(t57.field_rate, WITH_2C))
    assert fast["verdict"] == "FAIL" and fast["points"][(2.0, 2.0)]["q"] == pytest.approx(0.69, abs=0.01)
    for p in fast["points"].values():  # the field column reproduces the world it came from
        assert p["days_field_fit"] == pytest.approx(p["days"], rel=1e-9)


@pytest.mark.parametrize("world, paces, want", [
    ("law", UP_TO_1C, "PASS"), ("law", WITH_2C, "PASS"), ("field", UP_TO_1C, "PASS"), ("field", WITH_2C, "FAIL"),
    ("only rounds", UP_TO_1C, "FAIL"), ("only clock", UP_TO_1C, "FAIL")])
def test_verdict_under_check_up_noise(world, paces, want):
    """0.3 % scatter per cell and check-up. The wrong verdict (PASS for FAIL or FAIL for PASS) must stay rare."""
    k = t57.field_rate()
    slow = t57.field_rate(0.2, 0.2)
    rate = {"law": law_world((k / 100) ** 2, ((slow / 100) ** 2 - (k / 100) ** 2) / t57.pace(0.2, 0.2)), "field": t57.field_rate,
            # same storage and slowest pace, then only rounds or only the clock decide
            "only rounds": lambda *c: k if not c else slow * np.sqrt(t57.pace(*c) / t57.pace(0.2, 0.2)),
            "only clock": lambda *c: k if not c else slow}[world]
    rng = np.random.default_rng(57)
    got = [t57.judge(*cells(rate, paces, rng, 0.3))["verdict"] for _ in range(200)]
    opposite = {"PASS": "FAIL", "FAIL": "PASS"}[want]
    assert got.count(opposite) <= 4
    assert got.count(want) >= 110


def test_unusable_data_is_inconclusive_not_failed():
    store, pts = cells(t57.field_rate, [(0.2, 0.2), (1.0, 1.0)])
    assert t57.judge(store, pts)["verdict"] == "INCONCLUSIVE"  # one other pace only
    store, pts = cells(lambda *c: 0.05, UP_TO_1C)
    assert t57.judge(store, pts)["verdict"] == "INCONCLUSIVE"  # hardly any loss
    store, pts = cells(lambda *c: 0.4 if not c else 0.3, UP_TO_1C)
    assert t57.judge(store, pts)["verdict"] == "INCONCLUSIVE"  # use does not cost life


def test_script_refuses_without_approval(tmp_path, monkeypatch):
    card = tmp_path / "card.json"
    card.write_text('{"status": "DRAFT"}', encoding="utf-8")
    monkeypatch.setattr(t57, "CARD", card)
    with pytest.raises(SystemExit, match="not approved"):
        t57.main()


def test_reader_gives_the_points_of_the_card():
    """Which points, how many check-ups and whether the clocks agree; nothing about how the capacity went."""
    storage, points = t57.load(t57._files())
    assert set(points) == {(1.0, 1.0), (0.5, 0.5), (0.2, 0.2), (0.5, 1.0), (1.0, 0.5), (1.0, 2.0)}
    assert len(storage[0]) == 35 and storage[0][-1] == pytest.approx(885, abs=1)
    for c, (days, loss) in points.items():
        assert len(days) == 35 and loss[0] == 0 and np.all(np.diff(days) >= 0)
        if c != (1.0, 2.0):  # this one stood still for one interval
            assert days == pytest.approx(storage[0], abs=3)
