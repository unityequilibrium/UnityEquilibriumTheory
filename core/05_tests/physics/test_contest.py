"""Physics tests for wave CT1 (core/03_lanes/persistence/uet_contest.py). They check the field and the contestants, not who wins."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_contest as ct  # noqa: E402

pytestmark = pytest.mark.physics


@pytest.mark.parametrize("world", ct.WORLDS)
def test_field_against_members_followed_one_by_one(world):
    """Mean life and number seen of single kinds, from members with drawn birth times and drawn hits."""
    rng = np.random.default_rng(7)
    state = rng.bit_generator.state
    k = ct.draw(world, 6, rng)
    rng.bit_generator.state = state
    rng2 = np.random.default_rng(8)
    F, P = np.exp(rng.standard_normal(6)), np.exp(rng.standard_normal(6))
    assert F == pytest.approx(k["F"])
    for i in range(6):
        m = 400_000
        if world == "brightening":
            assert k["T"][i] < F[i] / P[i] and k["T"][i] > 0.35 * F[i] / P[i]
            continue
        empty = F[i] / (P[i] - k["S"][i])
        end = np.minimum(empty, rng2.exponential(1 / k["h"][i], m)) if k["h"][i] > 0 else np.full(m, empty)
        assert end.mean() == pytest.approx(k["T"][i], rel=0.01)
        per_birth = k["seen"][i] / (k["b"][i] * k["L"][i] ** k["room"][i])
        if world != "unsteady":
            assert per_birth == pytest.approx(k["T"][i], rel=1e-12)
        else:
            u = np.linspace(0, empty, 200001)
            g = [g for g in np.linspace(-1, 1, 2001) / k["T"][i] if abs(np.trapezoid(np.exp(-(k["h"][i] + g) * u), u) / per_birth - 1) < 0.01]
            assert g                                                     # some allowed growth of births gives this number


def test_brightening_kind_by_steps_in_time():
    rng = np.random.default_rng(9)
    state = rng.bit_generator.state
    k = ct.draw("brightening", 4, rng)
    rng.bit_generator.state = state
    F, P, _, _ = (np.exp(rng.standard_normal(4)) for _ in range(4))
    grow = rng.uniform(1, 10, 4)
    for i in range(4):
        # dF/dt = -P g^(1 - F/F0): x = share spent obeys g^-x = 1 - t P ln g / F0
        assert k["T"][i] == pytest.approx(F[i] / P[i] * (1 - 1 / grow[i]) / np.log(grow[i]), rel=1e-3)


def small_errors(monkeypatch, e=1e-3):
    monkeypatch.setattr(ct, "ERR", e)
    monkeypatch.setattr(ct, "ERR_L", e)


@pytest.mark.parametrize("world", ["one_store", "fed_hit", "worn", "borrowed"])
def test_with_everything_known_well_all_three_careful_ones_are_right(world, monkeypatch):
    small_errors(monkeypatch)
    said = ct.play(world, 3000, np.random.default_rng(10), all_known=True, depth=1e7)[0]
    for name in ("count", "expert", "premises"):
        right, wrong = said[name]
        assert right > 0.98 and wrong < 0.002


@pytest.mark.parametrize("world", ["one_store", "fed_hit", "worn", "borrowed"])
def test_ranges_hold_the_true_life_where_the_assumptions_hold(world):
    _, (a, _, _, kinds, keep, depth) = ct.play(world, 4000, np.random.default_rng(11))
    lo, hi, c_lo, c_hi = ct.ranges(a, 1 / depth)
    T = kinds[0]["T"][keep]
    assert ((lo <= T) & (T <= hi)).mean() > 0.95
    assert ((c_lo <= T) & (T <= c_hi)).mean() > 0.93
    assert np.all(lo <= hi)


@pytest.mark.parametrize("world", ["one_store", "worn", "borrowed"])
def test_turning_the_pair_round_turns_the_answer(world):
    _, (a, b, *_, depth) = ct.play(world, 2000, np.random.default_rng(12))
    for f in (ct.seen_more, ct.dim_lasts, ct.count, ct.expert):
        assert np.array_equal(f(a, b), -f(b, a))
    assert np.array_equal(ct.premises(a, b, 1 / depth), -ct.premises(b, a, 1 / depth))


def test_silence_when_nothing_is_reported():
    _, (a, b, *_, depth) = ct.play("fed_hit", 1000, np.random.default_rng(13))
    for k in (a, b):
        for i in ct.ITEMS:
            k[i] = np.full(1000, np.nan)
    assert not ct.count(a, b).any() and not ct.expert(a, b).any() and not ct.premises(a, b, 1 / depth).any()
    assert ct.seen_more(a, b).any() and ct.dim_lasts(a, b).any()
