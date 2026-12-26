"""Physics tests for wave US1 (core/03_lanes/persistence/uet_use_to_sight.py)."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_seen_and_lasting as vl  # noqa: E402
import uet_seen_but_gone as sg  # noqa: E402
import uet_use_to_sight as us  # noqa: E402

pytestmark = pytest.mark.physics


def draw(rng, n, spread_P, spread_F, s, h, kappa, a):
    """A crowd made by births and deaths: members alive at one moment, seen with weight P^kappa, followed for the time a."""
    P, F = np.exp(spread_P * rng.standard_normal(n)), np.exp(spread_F * rng.standard_normal(n))
    empty = F / (P * (1 - s))
    end = np.minimum(empty, rng.exponential(1 / h, n)) if h else empty
    window = np.quantile(end, 0.9999)
    keep = end <= window
    P, F, end = P[keep], F[keep], end[keep]
    born = -rng.uniform(0, window, len(P))
    alive = born + end > 0
    return P[alive], F[alive], -born[alive], (born + end)[alive] > a, P[alive] ** kappa


def bits(x, yes, w, bins):
    e = np.quantile(x, np.linspace(0, 1, bins + 1)[1:-1])
    i = np.digitize(x, e)
    tot = np.bincount(i, w, bins)
    p = np.bincount(i, w * yes, bins) / tot
    return us.coin((w * yes).sum() / w.sum()) - (tot * us.coin(p)).sum() / w.sum()


def test_chance_against_the_integral_over_ages():
    rng = np.random.default_rng(1)
    for F, P, s, h, a in zip(*rng.uniform([[0.3], [0.3], [0], [0.05], [0.01]], [[3], [3], [0.9], [3], [1]], (5, 25))):
        T = us.span(F, P, s)
        u = np.linspace(0, T, 400001)
        w = np.exp(-h * u)
        num = np.trapezoid(np.where(u + a < T, w, 0), u) * np.exp(-h * a)
        assert us.still_there(F, P, s, h, a) == pytest.approx(num / np.trapezoid(w, u), abs=1e-5)
        assert us.mean_life(F, P, s, h) == pytest.approx(vl.mean_life(F, P, s * P, h), rel=1e-12)
        assert us.still_there(F, P, s, 0, a) == pytest.approx(sg.alive_probability(a, 1.0, T), abs=1e-12)
    assert us.still_there(1.0, 1.0, 0.5, 1e-7, 0.3) == pytest.approx(us.still_there(1.0, 1.0, 0.5, 0, 0.3), rel=1e-6)


@pytest.mark.parametrize("kw", [dict(h=0.0, kappa=0.0, s=0.0), dict(h=0.7, kappa=0.0, s=0.3), dict(h=0.0, kappa=0.5, s=0.5)])
def test_a_crowd_of_births_and_deaths_gives_the_same_bits(kw):
    rng = np.random.default_rng(5)
    pop = us.Population(0.7, 0.7, (kw["s"],), (1.0,), kw["h"], kw["kappa"])
    a = 0.4 * pop.typical_life()
    P, F, age, yes, w = draw(rng, 6_000_000, 0.7, 0.7, kw["s"], kw["h"], kw["kappa"], a)
    assert (w * yes).sum() / w.sum() == pytest.approx((pop.w * pop.answer(a)).sum(), abs=0.01)
    assert bits(P, yes, w, 60) == pytest.approx(pop.known_by_burn(a), abs=0.01)
    assert bits(P * np.exp(0.7 * rng.standard_normal(len(P))), yes, w, 60) == pytest.approx(pop.known_by_brightness(a, 0.7), abs=0.01)
    assert bits(P / F, yes, w, 80) == pytest.approx(pop.known_by_kind(a, "P", "F", "s"), abs=0.01)      # only the ratio counts
    left = F / (P * (1 - kw["s"])) - age
    assert bits((left > a) * 1.0 + 1e-9 * rng.random(len(P)), yes, w, 400) == pytest.approx(pop.known_by_all(a), abs=0.01)


def test_bits_only_fall_along_the_chain():
    rng = np.random.default_rng(2)
    for _ in range(25):
        pop = us.Population(rng.uniform(0.2, 1.5), rng.uniform(0, 1.5), (0.0, rng.uniform(0.2, 0.95)), (0.5, 0.5), rng.choice([0, 0.3, 2]), rng.choice([0, 1, 1.5]), n=41)
        a = rng.uniform(0.05, 1.5) * pop.typical_life()
        chain = [pop.doubt(a), pop.known_by_all(a), pop.known_by_kind(a, "P", "F", "s"), pop.known_by_kind(a, "P", "F"), pop.known_by_burn(a),
                 pop.known_by_brightness(a, 0.3), pop.known_by_brightness(a, 1.0), pop.known_by_brightness(a, 4.0)]
        assert np.all(np.diff(chain) <= 1e-9) and chain[-1] >= -1e-9


def test_sharp_and_useless_ends_of_the_blur():
    pop = us.Population()
    a = 0.3 * pop.typical_life()
    assert pop.known_by_brightness(a, 0.2) == pytest.approx(pop.known_by_burn(a), rel=0.06)
    assert pop.known_by_brightness(a, 60) < 1e-3
    gap = [pop.known_by_burn(a) - pop.known_by_brightness(a, b) for b in (0.4, 0.2)]
    assert gap[0] / gap[1] == pytest.approx(4, rel=0.15)                       # a small blur costs its square


def test_all_known_and_no_hits_is_certain():
    """Result 6: with the store left and the net loss known the age of the news decides."""
    for kw in (dict(), dict(spread_F=0), dict(s=(0, 0.8), births=(0.3, 0.7))):
        pop = us.Population(**kw)
        for r in (0.1, 0.5, 1.5):
            a = r * pop.typical_life()
            assert pop.known_by_all(a) == pytest.approx(pop.doubt(a), abs=1e-12)


def test_when_hits_decide_nothing_known_then_helps():
    known = []
    for h in (1, 10, 100, 1000):
        pop = us.Population(0.7, 0.7, h=float(h))
        known.append(pop.known_by_all(0.5 / h))
    assert known[0] > known[1] > known[2] > known[3] and known[3] < 2e-3
    assert pop.doubt(0.5 / h) == pytest.approx(us.coin(np.exp(-0.5)), abs=2e-3)


def test_a_steady_share_only_stretches_the_life():
    free, fed = us.Population(), us.Population(s=(0.9,))
    assert fed.typical_life() == pytest.approx(10 * free.typical_life(), rel=1e-12)
    a = 0.3 * free.typical_life()
    assert fed.known_by_burn(10 * a) == pytest.approx(free.known_by_burn(a), rel=1e-12)
    assert fed.doubt(a) < 0.9 * free.doubt(a)


def test_selection_by_brightness_is_a_shift():
    sP, kappa = 0.8, 1.5
    seen, all_ = us.Population(sP, 0.5, kappa=kappa), us.Population(sP, 0.5)
    a = 0.2
    assert (seen.w * seen.answer(a)).sum() < 0.8 * (all_.w * all_.answer(a)).sum()
    assert seen.known_by_burn(a) == pytest.approx(all_.known_by_burn(a * np.exp(kappa * sP**2)), rel=1e-4)


def test_results_7_and_8_come_out_of_the_same_weights():
    life = np.geomspace(1, 100, 9)
    for kappa, m in ((1.5, 1.0), (1.5, 0.5), (1.0, 1.0), (0.0, 1.0), (1.5, 1.4)):
        P = life**-m
        seen = us.mean_life(life * P, P, 0.0, 0.0) * P**kappa
        assert np.polyfit(np.log(life), np.log(seen), 1)[0] == pytest.approx(1 - kappa * m, abs=1e-12)
    for s in (0, 0.5, 0.9):
        assert 1.7 * us.span(2.3, 1.7, s) / 2.3 == pytest.approx(1 / (1 - s), rel=1e-12)      # burnt over a life, in stores


def test_numbers_of_the_example_and_of_the_carrier():
    vals = []
    for n in (41, 81, 161):
        pop = us.Population(n=n)
        a = 0.3 * pop.typical_life()
        vals.append([pop.doubt(a), pop.known_by_kind(a, "P", "F", "s"), pop.known_by_burn(a), pop.known_by_brightness(a, 1.0)])
    vals = np.array(vals)
    assert np.abs(vals[2] - vals[1]).max() < 0.003
    d, kind, burn, bright = vals[2]
    assert d - kind > kind - burn > burn - bright > 0                              # age, then store, then blur
    assert vals[2] == pytest.approx([0.916, 0.508, 0.192, 0.089], abs=0.002)
    r = us.received(3.828e26, 10 * 3.0857e16, 3.8e-5)
    assert us.most_bits_per_second(r, 310) == pytest.approx(4.1e6, rel=0.02)
    assert us.photon_blur(r, 0.1, 5.5e-7) == pytest.approx(0.017, rel=0.03)


def test_each_feature_is_the_one_named():
    """With a wide spread of F and a narrow one of P the store tells far more than the burn, and s alone tells only if it differs."""
    pop = us.Population(0.3, 1.2)
    a = 0.3 * pop.typical_life()
    assert pop.known_by_kind(a, "P") == pytest.approx(pop.known_by_burn(a), abs=1e-12)
    assert pop.known_by_kind(a, "F") > 5 * pop.known_by_kind(a, "P") and abs(pop.known_by_kind(a, "s")) < 1e-12
    mixed = us.Population(0.3, 0.3, (0.0, 0.95), (0.8, 0.2))
    a = 0.3 * mixed.typical_life()
    assert mixed.known_by_kind(a, "s") > 5 * max(mixed.known_by_kind(a, "P"), mixed.known_by_kind(a, "F"))
