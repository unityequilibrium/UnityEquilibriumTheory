"""Physics tests for wave VL1 (core/03_lanes/persistence/uet_seen_and_lasting.py): being seen, being many, lasting."""

import importlib
from math import exp, inf, log

import numpy as np
import pytest
from scipy.integrate import quad

vl = importlib.import_module("core.03_lanes.persistence.uet_seen_and_lasting")
s1 = importlib.import_module("core.03_lanes.persistence.uet_observed_selection")

pytestmark = pytest.mark.physics


def _draws(n, seed):
    rng = np.random.default_rng(seed)
    for _ in range(n):
        P = 10 ** rng.uniform(-1, 1)
        yield rng.uniform(0.2, 5), P, P * rng.uniform(0, 0.98), 10 ** rng.uniform(-2, 1)  # F, P, c, h


def test_mean_life_and_mean_store_match_direct_integrals():
    for F, P, c, h in _draws(40, 1):
        t = F / (P - c)
        life = quad(lambda a: exp(-h * a), 0, t, epsrel=1e-12)[0]
        store = quad(lambda a: (F - (P - c) * a) * exp(-h * a), 0, t, epsrel=1e-12)[0] / life
        assert vl.mean_life(F, P, c, h) == pytest.approx(life, rel=1e-9)
        assert vl.mean_store_of_the_living(F, P, c, h) == pytest.approx(store, rel=1e-7)


def test_energy_balance_of_a_steady_population():
    """Stores brought by births + intake = burn + stores lost to hits."""
    for F, P, c, h in _draws(40, 2):
        b, n = 0.7, 0.7 * vl.mean_life(F, P, c, h)
        J = b * F + n * c
        assert J == pytest.approx(n * P + n * h * vl.mean_store_of_the_living(F, P, c, h), rel=1e-7)
        assert vl.present_on_shared_food(J, F, P, c, h) == pytest.approx(n, rel=1e-7)


def test_one_budget_gives_the_registered_result_and_kipping_eq_4():
    rng = np.random.default_rng(3)
    for _ in range(100):
        b, F, P, eps = rng.uniform(0.1, 3, 4)
        for D in (1, 2, 3):
            ref = s1.observed_count(b, F, P, eps, 1e-3, D) / s1.observed_count(1, 1, 1, 1, 1e-3, D)
            assert vl.seen(b, F, P, 0, 0, eps, D / 2) == pytest.approx(ref, rel=1e-10)
        # Kipping: share f loud for a share t of the life with a share a of the energy, against f a^1.5 t^-0.5
        f, a, t = rng.uniform(0.01, 1, 3)
        assert vl.seen(f, a, a / t, 0, 0, 1, 1.5) / vl.seen(1, 1, 1, 0, 0, 1, 1.5) == pytest.approx(f * a**1.5 * t**-0.5, rel=1e-10)


def test_what_brightness_says_about_life_matches_the_slope():
    for F, P, c, h in _draws(40, 4):
        k = 1e-5
        slope = log(vl.mean_life(F, P * (1 + k), c * (1 + k), h) / vl.mean_life(F, P * (1 - k), c * (1 - k), h)) / log((1 + k) / (1 - k))
        assert -slope == pytest.approx(vl.life_from_burn(F, P, c, h), abs=1e-6)
    assert vl.life_from_burn(1, 1, 0, 0) == 1.0  # one budget, no hits
    assert vl.life_from_burn(1, 1, 1, 0.1) == 0.0  # fed
    near = [vl.life_from_burn(1, 1, q, 0.1) for q in (0, 0.9, 0.99, 0.999)]
    assert all(b < a for a, b in zip(near, near[1:])) and near[-1] < 1e-3


def test_the_turning_point_is_one_over_kappa():
    T = np.array([1.0, 10.0])
    for kappa in (0.5, 1.0, 1.5):
        for m in (-3.0, 0.3, 0.9 / kappa, 1.1 / kappa, 2.5):
            P = T ** (-m)
            # hits alone set the lives, burn is fed: lives and burns can be chosen freely
            S = [vl.seen(1, 1, p, p, 1 / t, 1, kappa) for p, t in zip(P, T)]
            assert (S[0] > S[1]) == vl.leans_to_short_lived(m, kappa)
            assert S[1] / S[0] == pytest.approx(10 ** (1 - kappa * m), rel=1e-10)


def test_fed_and_starving_worlds_in_a_simulated_sky():
    """Two types, one burning 25 times more. Same energy supply per volume. Births, deaths and places are drawn; nothing is assumed."""
    rng = np.random.default_rng(5)
    J, big = 1.0, 25.0
    # one budget: life F/P; fed: life 1/h whatever the burn, births set by the food
    budget = [dict(F=1.0, P=p, c=0.0, h=0.0, eps=1.0, b=J) for p in (1.0, big)]
    h, F = 0.02, 0.05
    fed = [dict(F=F, P=p, c=p, h=h, eps=1.0, b=h * vl.present_on_shared_food(J, F, p, p, h)) for p in (1.0, big)]
    for world, life in ((budget, 1 / big), (fed, 1.0)):
        n, s, T = vl.snapshot(world, rng, size=45.0, reach=9.0)
        assert min(*n, *s) > 1500
        assert n[1] / n[0] == pytest.approx(1 / big, rel=0.05)  # many: misled the same way ...
        assert s[1] / s[0] == pytest.approx(big**0.5, rel=0.1)
        assert T[1] / T[0] == pytest.approx(life, rel=0.05)  # ... lasting: only one budget links it to burn


def test_reading_back_the_lives_from_the_seen():
    rng = np.random.default_rng(6)
    for kappa in (0.0, 1.0, 1.5):
        a = dict(b=rng.uniform(1, 2), F=1.0, P=3.0, c=2.0, h=0.4, eps=0.5)
        z = dict(b=rng.uniform(3, 4), F=2.0, P=0.7, c=0.1, h=0.1, eps=0.9)
        S = vl.seen(**a, kappa=kappa) / vl.seen(**z, kappa=kappa)
        got = vl.life_ratio_from_sight(S, a["b"] / z["b"], a["eps"] * a["P"] / (z["eps"] * z["P"]), kappa)
        true = vl.mean_life(1, 3, 2, 0.4) / vl.mean_life(2, 0.7, 0.1, 0.1)
        assert got == pytest.approx(true, rel=1e-10)
        # 'the seen have lasted' is off by exactly births times brightness^kappa; the two can cancel, but only by chance
        assert S / true == pytest.approx(a["b"] / z["b"] * (1.5 / 0.63) ** kappa, rel=1e-10)


def test_remains_weigh_a_type_by_the_energy_it_burnt():
    """Drop remains in proportion to the burn, let them decay at one rate, count what lies there: kappa = 1."""
    rng = np.random.default_rng(7)
    decay, window = 0.05, 400.0
    found, expect = [], []
    for F, P, c, h in ((1.0, 1.0, 0.0, 0.0), (1.0, 20.0, 0.0, 0.0), (1.0, 5.0, 5.0, 0.5)):
        b = 20.0
        k = rng.poisson(b * window)
        born = -window * rng.random(k)
        life = np.minimum(F / (P - c) if c < P else inf, rng.exponential(1 / h, k) if h > 0 else inf)
        end = np.minimum(born + life, 0.0)
        found.append(float((P / decay * (np.exp(decay * end) - np.exp(decay * born))).sum()))
        expect.append(vl.seen(b, F, P, c, h, 1.0, vl.REMAINS) / decay)
    assert found == pytest.approx(expect, rel=0.06)
    assert found[1] / found[0] == pytest.approx(1.0, rel=0.06)  # on one budget remains do not care how fast it was burnt
