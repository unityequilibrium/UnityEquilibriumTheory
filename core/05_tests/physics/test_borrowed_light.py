"""Physics tests for wave BL1 (core/03_lanes/persistence/uet_borrowed_light.py)."""

import sys
from pathlib import Path

import numpy as np
import pytest
from scipy.special import logsumexp
from scipy.stats import nbinom

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_borrowed_light as bl  # noqa: E402
import uet_no_temperature as nt  # noqa: E402

pytestmark = pytest.mark.physics


def test_nothing_is_seen_when_all_is_at_one_temperature():
    rng = np.random.default_rng(1)
    for x, r in zip(rng.uniform(0.05, 12, 30), rng.uniform(0, 1, 30)):
        n = bl.photons(x)
        assert bl.sent(r, n, n) == pytest.approx(n, rel=1e-12)
        assert bl.evidence(bl.sent(r, n, n), x) == pytest.approx(0, abs=1e-12)
    came, out, burnt = bl.stone(0.4, 300.0, 0.3, 300.0)
    assert max(abs(came), abs(out), abs(burnt)) < 1e-9 * bl.SIGMA * 300**4


def test_two_ways_to_be_seen_add_up():
    rng = np.random.default_rng(2)
    for r, a, o, b in rng.uniform(0.01, 1, (30, 4)):
        assert bl.sent(r, a, o) - b == pytest.approx((o - b) + r * (a - o), abs=1e-14)
    z = 1.3
    warm, lit, dark = bl.photons(z / 1.2), bl.photons(z / 20), 0.0
    b = bl.photons(z)
    assert bl.evidence(bl.sent(0.0, lit, warm), z) > 0 and bl.evidence(bl.sent(0.5, lit, b), z) > 0
    assert bl.evidence(dark, z) == pytest.approx(np.log1p(b), rel=1e-12)       # a shadow is evidence too


def test_evidence_is_the_divergence_of_photon_counts():
    k = np.arange(4000)
    for z, n in ((0.7, 2.0), (0.7, 0.2), (2.0, 0.5), (0.1, 25.0)):
        nb = bl.photons(z)
        ln_p = k * np.log(n / (1 + n)) - np.log1p(n)
        ln_q = k * np.log(nb / (1 + nb)) - np.log1p(nb)
        assert bl.evidence(n, z) == pytest.approx((np.exp(ln_p) * (ln_p - ln_q)).sum(), rel=1e-9)


@pytest.mark.parametrize("n,z", [(1.5, 1.0), (0.2, 1.0)])
def test_background_passes_for_the_thing_at_the_rate_given(n, z):
    """Exact counts over M modes, thing accepted 9 times in 10: -ln(chance the background is accepted)/M tends to the evidence."""
    nb, off = bl.photons(z), []
    for M in (300, 3000, 30000):
        thing, wall = nbinom(M, 1 / (1 + n)), nbinom(M, 1 / (1 + nb))
        k = np.arange(thing.ppf(0.1), thing.ppf(0.1) + 40 * M) if n > nb else np.arange(0, thing.ppf(0.9) + 1)
        ln = logsumexp(wall.logpmf(k))
        off.append(1 - (-ln / M) / bl.evidence(n, z))
    off = np.abs(off)
    assert off[0] > 2 * off[1] > 4 * off[2] and off[2] < 0.03


def test_evidence_of_a_warm_body_is_petelas_usable_energy():
    for T, Tb in ((5772, 300), (310, 293), (200, 300), (1000, 999), (30, 2.725)):
        assert bl.K_B * Tb * bl.warm_body_evidence(T, Tb) == pytest.approx(bl.petela(T, Tb), rel=1e-6, abs=1e-9 * bl.SIGMA * T**4)


def test_a_thing_as_warm_as_its_surroundings_never_adds_usable_energy():
    rng = np.random.default_rng(3)
    for z, up, r in zip(rng.uniform(0.05, 6, 40), rng.uniform(0.02, 30, 40), rng.uniform(0, 1, 40)):
        n_in, b = up * bl.photons(z), bl.photons(z)
        out, came = bl.evidence(bl.sent(r, n_in, b), z), bl.evidence(n_in, z)
        assert out <= r * came + 1e-12                                          # and not even the share it bounces
    hot = bl.photons(0.5)
    assert bl.evidence(bl.sent(0.3, bl.photons(1.0), hot), 1.0) > 0               # its own warmth does


def test_stone_in_sunlight():
    share = nt.SUN_DILUTION
    came, out, burnt = bl.stone(0.3, 5772.0, share, 300.0)
    assert came == pytest.approx(share * bl.petela(5772, 300), rel=1e-6)
    assert out / came == pytest.approx(0.229, abs=0.002) and burnt / came == pytest.approx(0.771, abs=0.002)
    white = bl.stone(1.0, 5772.0, share, 300.0)
    known = nt.scattered_light_share(5772, share, 300) / (1 - 4 / 3 * 300 / 5772 + (300 / 5772) ** 4 / 3)      # wave NT1, other route
    assert white[1] / white[0] == pytest.approx(known, rel=1e-3)
    sent_on = [bl.stone(r, 5772.0, share, 300.0)[1] for r in (0, 0.2, 0.5, 1)]
    assert abs(sent_on[0]) < 1e-9 * came and np.all(np.diff(sent_on) > 0)


@pytest.mark.parametrize("own,power,k", [(False, 4, 0.75), (True, 2, 1.5)])
def test_counts_in_space_of_things_that_bounce_light(own, power, k):
    rng = np.random.default_rng(4)
    n = 4_000_000
    d = rng.random(n) ** (1 / 3)
    seen = []
    for R, r in ((1.0, 0.1), (2.0, 0.1), (1.0, 0.4), (1.5, 0.3)):
        hits = (r * R**2 / d**power > 0.4 * 2**2 / 0.9**power / 1.5).sum()          # none fills the whole room
        seen.append((bl.seen_weight(R, r, own), hits))
    w, h = np.array(seen).T
    assert h.min() > 1500 and h / h[0] == pytest.approx(w / w[0], rel=0.08)
    assert bl.seen_weight(3.0, 0.2, own) == pytest.approx((0.2 * 9) ** k, rel=1e-12)


def test_borrowed_light_leans_to_the_long_lived():
    """Equal births per size, life ~ R^q: seen ~ life^(1 + 2 k / q); own light with one store leans the other way."""
    R = np.geomspace(1, 30, 12)
    for q in (0.5, 1.0, 2.0):
        for own, k in ((False, 0.75), (True, 1.5)):
            life = R**q
            slope = np.polyfit(np.log(life), np.log(life * bl.seen_weight(R, 0.1, own)), 1)[0]
            assert slope == pytest.approx(1 + 2 * k / q, rel=1e-10) and slope > 1
    assert 1 - 1.5 * 1.0 < 0
