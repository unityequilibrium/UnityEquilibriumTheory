"""Physics tests for wave GB1 (core): what a black hole gives back, and what hangs on the answer."""

import sys
from math import log, pi
from pathlib import Path

import numpy as np
import pytest
from scipy.integrate import quad

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_black_hole_divider as bh  # noqa: E402
import uet_given_back as gb  # noqa: E402

pytestmark = pytest.mark.physics

LN2 = log(2.0)


def disorder(rho):
    p = np.linalg.eigvalsh(rho)
    p = p[p > 1e-14]
    return -np.sum(p * np.log(p))


def test_losing_the_record_costs_no_energy_and_exactly_t0_times_the_entropy():
    rng = np.random.default_rng(3)
    for d, temp in ((2, 0.7), (5, 1.3), (9, 0.2)):
        z = rng.normal(size=(d, d)) + 1j * rng.normal(size=(d, d))
        h = z + z.conj().T
        v = rng.normal(size=d) + 1j * rng.normal(size=d)
        v /= np.linalg.norm(v)
        kept = np.outer(v, v.conj())
        lost = gb.record_lost(kept, h)
        assert np.trace(lost).real == pytest.approx(1.0, abs=1e-12)
        assert np.trace(lost @ h).real == pytest.approx(np.trace(kept @ h).real, abs=1e-12)
        s = disorder(lost)
        assert s > 0.1
        assert gb.usable(kept, h, temp) - gb.usable(lost, h, temp) == pytest.approx(temp * s, rel=1e-10)
        # the same loss, made by partners without energy, one for each level
        e, u = np.linalg.eigh(h)
        whole = u * (u.conj().T @ v)  # whole[x, partner]
        assert np.allclose(whole @ whole.conj().T, lost, atol=1e-12)
        rest = u @ np.diag(np.exp(-(e - e[0]) / temp)) @ u.conj().T
        assert gb.usable(rest / np.trace(rest).real, h, temp) == pytest.approx(0.0, abs=1e-10)


def test_beside_the_energy_the_answer_is_worth_little():
    m, around = 1e12, 1e10
    # sum up the light the hole gives as it shrinks: dS_light = beta dE / T_H
    s, _ = quad(lambda x: gb.BETA * bh.C_LIGHT**2 / bh.hawking_temperature(x), 0.0, m)
    assert gb.record_worth_share(m, around) == pytest.approx(around * s / (m * bh.C_LIGHT**2), rel=1e-9)
    assert gb.record_worth_share(m, bh.hawking_temperature(m)) == pytest.approx(gb.BETA / 2, rel=1e-9)
    assert gb.record_worth_share(gb.M_SUN, 2.1977e-30) == pytest.approx(2.64e-23, rel=0.01)


def test_mean_entropy_of_a_part_is_pages():
    assert gb.page_entropy(1, 7) == pytest.approx(0.0, abs=1e-12)
    assert gb.page_entropy(4, 32) == pytest.approx(gb.page_entropy(32, 4), rel=1e-12)
    assert gb.page_entropy(8, 512) == pytest.approx(log(8) - 63 / 8192, abs=1e-6)  # ln m - (m^2 - 1)/(2 m n)
    rng = np.random.default_rng(0)
    got = []
    for _ in range(300):
        z = rng.normal(size=(4, 8)) + 1j * rng.normal(size=(4, 8))
        got.append(gb._entropy(z / np.linalg.norm(z)))
    assert np.mean(got) == pytest.approx(gb.page_entropy(4, 8), abs=0.01)


def test_the_mixer_is_a_fair_pure_whole():
    b = gb.Mixer(6, 1, 3, seed=2)
    assert np.sum(np.abs(b.psi) ** 2) == pytest.approx(1.0, rel=1e-12)
    # note and early light are evenly mixed and know nothing of each other
    t = b.psi.reshape(2**6, 2**4)
    assert np.allclose(t.conj().T @ t, np.eye(16) / 16, atol=1e-12)
    with pytest.raises(ValueError, match="room"):
        gb.Mixer(4, 1, 4)


def test_a_young_hole_tells_only_after_half():
    told = [np.mean([gb.Mixer(9, 1, 0, s).told(o) for s in range(3)]) for o in range(10)]
    assert told[0] == pytest.approx(0.0, abs=1e-9) and told[9] == pytest.approx(1.0, abs=1e-9)
    assert max(told[:4]) < 0.08 and min(told[6:]) > 0.92
    assert told[3] / told[2] == pytest.approx(4.0, rel=0.1)  # each piece of light short of half costs a factor four
    # what the light knows and what is left in the hole knows add up to all of it: told(o) + told by the rest = 1
    assert told[4] + told[5] == pytest.approx(1.0, abs=0.02)
    # a larger hole is sharper
    assert np.mean([gb.Mixer(6, 1, 0, s).told(2) for s in range(6)]) > 2 * told[3]


def test_an_old_hole_tells_at_once_but_only_to_one_who_kept_the_early_light():
    held = [np.mean([gb.Mixer(8, 1, 7, s).told(o) for s in range(3)]) for o in range(9)]
    loose = [np.mean([gb.Mixer(8, 1, 7, s).told(o, with_early=False) for s in range(3)]) for o in range(9)]
    assert held[0] == pytest.approx(0.0, abs=1e-9)  # before anything new is out the early light knows nothing of the thing
    assert held[2] > 0.9 and held[4] > 0.99
    assert max(loose[:6]) < 0.03 and loose[8] == pytest.approx(1.0, abs=1e-9)
    # two things need about two pieces of light more than one
    two = np.mean([gb.Mixer(8, 2, 6, s).told(2) for s in range(3)])
    assert two < held[2] - 0.1
    b = gb.Mixer(6, 2, 2, seed=1)
    assert b.told(0) == pytest.approx(0.0, abs=1e-9) and b.told(6) == pytest.approx(1.0, abs=1e-9)


def test_nobody_can_tell_early():
    for out in (2, 3, 4):
        mean = np.mean([gb.lead_over_a_coin(12, out, s) for s in range(6)])
        bound = 2 ** ((2 * out - 12) / 2) / 4
        assert 0.8 * bound < mean < 1.02 * bound
    assert gb.lead_over_a_coin(10, 10) == pytest.approx((1 - 2**-10) / 2, rel=1e-6)  # all out: told for sure
    s0 = 4 * pi * (gb.M_SUN / gb.M_P) ** 2
    left = 0.99 ** (2 / 3)
    assert gb.log10_lead(gb.M_SUN, 0.01) == pytest.approx((gb.BETA * (1 - left) - left) * s0 / 2 / log(10), rel=1e-6)
    assert gb.log10_lead(gb.M_SUN, 0.01) == pytest.approx(-2.24e76, rel=0.01)
    small = 5 * gb.M_P  # where the hole's own size does not swamp the factor in front
    assert gb.log10_lead(small, gb.half_way()) == pytest.approx(-log(4) / log(10), abs=1e-6)


def test_half_way_and_life():
    # follow the hole down: dM/dt = -1/(3 LIFE M^2), light gains beta times what the hole loses
    x = np.linspace(0, 1, 200001)
    left = (1 - x) ** (2 / 3)
    i = np.argmax(gb.BETA * (1 - left) >= left)
    assert x[i] == pytest.approx(gb.half_way(), abs=1e-5)
    assert gb.half_way() == pytest.approx(0.5381, abs=1e-4)  # Page 2013
    assert gb.lifetime(gb.M_SUN) / gb.YEAR == pytest.approx(1.159e67, rel=1e-3)  # Page 2013
    assert gb.lifetime(gb.mass_of_life(1e17)) == pytest.approx(1e17, rel=1e-12)
    # photons and gravitons only is of the size of the plain black-body estimate used in earlier waves
    assert 0.2 < gb.lifetime(1e12) / bh.evaporation_time_closed_form(1e12) < 5


def test_who_starts_to_gather_too_late_gets_nothing():
    life, w = 100.0, 3.0
    assert gb.light_in_hand(0.0, life, w) == 1.0 == gb.light_in_hand(2.9, life, w)
    # entropy of the light still to come and of the last w, summed along the life
    f, _ = quad(lambda t: (2 / 3) * (1 - t / life) ** (-1 / 3) / life, 40.0 - w, life)
    assert gb.light_in_hand(40.0, life, w) == pytest.approx(f, rel=1e-6)
    t = gb.latest_start(life, w)
    assert gb.light_in_hand(t, life, w) == pytest.approx(0.5, rel=1e-12)
    assert gb.record_in_hand(gb.light_in_hand(t + 0.1, life, w)) == 0.0 < gb.record_in_hand(gb.light_in_hand(t - 0.1, life, w))
    long = gb.longest_life_without_keeping(w)
    assert gb.light_in_hand(long, long, w) == pytest.approx(0.5, rel=1e-12)
    assert long / w == pytest.approx(2.828, abs=1e-3)


def test_a_part_of_the_light_up_to_half_tells_nothing():
    n = 16
    for held in (4, 8, 12, 14):
        s = gb.page_entropy(2**held, 2 ** (n - held))
        assert (held * LN2 - s) / (n * LN2) == pytest.approx(gb.record_in_hand(held / n), abs=0.05)
    assert gb.record_in_hand(0.3) == 0.0 and gb.record_in_hand(1.0) == 1.0


def test_numbers_for_real_holes():
    import uet_cosmic_divider as cd

    w = LN2 / cd.H_L
    assert w / gb.YEAR / 1e9 == pytest.approx(12.1, abs=0.1)
    long = gb.longest_life_without_keeping(w)
    assert long / gb.YEAR / 1e9 == pytest.approx(34.4, abs=0.2)
    assert gb.mass_of_life(long) == pytest.approx(2.9e11, rel=0.02)
    # kept and given late: far longer than the hole itself, and as the fourth power of the mass
    assert gb.late_giving(gb.M_SUN) / gb.YEAR == pytest.approx(1.9e103, rel=0.02)
    assert gb.late_giving(2.0) / gb.late_giving(1.0) == pytest.approx(16.0, rel=1e-9)
    assert gb.late_giving(gb.M_P) == pytest.approx(16 * pi**2 * gb.T_P, rel=1e-6)
    assert gb.M_P == pytest.approx(2.176434e-8, rel=1e-5) and gb.T_P == pytest.approx(5.391247e-44, rel=1e-5)
