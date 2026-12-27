"""Physics tests of wave NR1: a ball too heavy has no cold rest, whatever it is made of."""

import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "03_lanes" / "persistence"))
import uet_no_place_to_rest as nr  # noqa: E402
import uet_own_gravity as og  # noqa: E402

pytestmark = pytest.mark.physics


def test_push_of_the_crowd():
    """Pressure is n^2 d(e/n)/dn, and goes as n^(5/3) for slow and n^(4/3) for fast particles."""
    for x in np.geomspace(1e-3, 300, 40):
        h = 1e-4
        n, e = [], []
        for q in (x * (1 - h), x * (1 + h)):
            n.append(q**3)
            e.append(nr.crowd(q, nr.M_E)[1] / q**3)
        p = x**6 * (e[1] - e[0]) / (n[1] - n[0])
        # for slow particles the rest energy hides the motion, so digits are lost there
        assert p == pytest.approx(nr.crowd(x, nr.M_E)[0], rel=1e-6 + 1e-10 / x**2)
    power = lambda x: np.log(nr.crowd(1.001 * x, nr.M_E)[0] / nr.crowd(x, nr.M_E)[0]) / (3 * np.log(1.001))
    assert power(1e-3) == pytest.approx(5 / 3, rel=1e-5)
    assert power(1e3) == pytest.approx(4 / 3, rel=1e-5)


def test_greatest_mass_of_a_cold_star():
    """The limit of one zone is the mass that whole cold stars, layer by layer, come up to, never beyond; and they get smaller as they get heavier."""
    for mu in (2.0, 56 / 26):
        top = nr.greatest_mass(mu)
        m, r = np.array([og.cold_star(x, mu)[:2] for x in (0.5, 1, 3, 10, 50, 200)]).T
        assert np.all(np.diff(m) > 0) and np.all(np.diff(r) < 0)
        assert np.all(m / nr.M_SUN < top)
        assert m[-1] / nr.M_SUN == pytest.approx(top, rel=1e-3)
    assert nr.greatest_mass(2.0) == pytest.approx(1.456, abs=0.001)


def test_rest_only_below_the_limit():
    """Below the limit there is a cold rest, close to that of slow electrons for light balls and denser for heavy ones; above it none. Without a top speed all have one."""
    top = nr.greatest_mass(2.0)
    assert nr.rest_density(1e-3, 2.0) == pytest.approx(nr.rest_density_no_top_speed(1e-3, 2.0), rel=0.03)
    past = 0.0
    for share in (0.01, 0.1, 0.3, 0.6, 0.9, 0.99, 0.999):
        d = nr.rest_density(share * top, 2.0)
        assert d > past and d > nr.rest_density_no_top_speed(share * top, 2.0)
        assert abs(nr.warmth(share * top, d, 1.0, 2.0)) < 1e-6 * nr.warmth(share * top, d / 2, 1.0, 2.0)
        past = d
    for share in (1.001, 1.05, 2.0, 30.0):
        assert nr.rest_density(share * top, 2.0) is None
        assert min(nr.warmth(share * top, d, 1.0, 2.0) for d in np.geomspace(1e-2, 1e25, 600)) > 0
        assert np.isfinite(nr.rest_density_no_top_speed(share * top, 2.0))


def test_three_fates_of_a_losing_ball():
    """Below the limit: hottest, then cold. A little above: hottest, a dip, hot again. Above 1.115 times: only hotter."""
    top = nr.greatest_mass(2.0)
    late = lambda share, d: nr.warmth(share * top, d, 1.75, 2.0)
    below, above = nr.hottest(0.999 * top, 1.75, 2.0), nr.hottest(1.001 * top, 1.75, 2.0)
    assert below[0] == pytest.approx(above[0], rel=5e-3)  # smooth: masses 0.2 % apart; the hottest state does not see the limit
    assert below[0] == pytest.approx(5.0e8, rel=0.01)
    slope = late(0.999, below[1] * 1.001) - late(0.999, below[1] / 1.001)
    assert abs(slope) < 1e-5 * below[0]
    assert late(0.999, 1e19) < 0 < late(1.001, 1e19)
    assert late(1.001, 1e25) > 5 * above[0]
    assert nr.hottest(1.110 * top, 1.75, 2.0) is not None
    assert nr.hottest(1.120 * top, 1.75, 2.0) is None
    # all the way it is the loss that shrinks it
    for share in (0.3, 0.9, 1.001, 1.05, 1.2, 5.0):
        for d in np.geomspace(1e3, 1e20, 60):
            if late(share, d) > 0:
                assert nr.given_by_shrinking(share * top, d, 1.75, 2.0) > 0


def test_stiffest_stuff_has_a_limit_too():
    """Sound at the speed of light at most: greatest mass, its size, and what is given on the way."""
    p, m, r, rest = nr.heaviest(nr.stiffest, 0.1, 30)
    assert nr.suns_and_km(m, r, nr.NUCLEI)[0] == pytest.approx(4.07, abs=0.01)
    assert nr.suns_and_km(m, r, 2 * nr.NUCLEI)[0] == pytest.approx(2.9, abs=0.05)  # Kalogera and Baym 1996
    assert r / (2 * m) == pytest.approx(1.412, abs=0.002)
    assert nr.slower(m, r) == pytest.approx(1.85, abs=0.005)
    assert 1 - m / rest == pytest.approx(0.245, abs=0.001)  # about 25 %: Lattimer and Prakash 2010
    # up to there heavier balls sit nearer to their horizon and have given more
    b = [nr.ball(q, nr.stiffest) for q in np.geomspace(0.02, p, 8)]
    assert all(x[0] < y[0] and x[1] / x[0] > y[1] / y[0] and x[0] / x[2] > y[0] / y[2] for x, y in zip(b, b[1:]))
    # another density at the surface changes the scale only
    d = 3.7
    m2, r2, _ = nr.ball(p * d, lambda q: nr.stiffest(q, d))
    assert m2 * np.sqrt(d) == pytest.approx(m, rel=1e-6) and r2 * np.sqrt(d) == pytest.approx(r, rel=1e-6)


def test_stiffest_stuff_is_what_it_says():
    """Sound speed one, and rest mass follows from the first law, d ln n = de / (e + p)."""
    for p in np.geomspace(0.01, 100, 20):
        h = 1e-5 * p
        (e1, n1), (e2, n2) = nr.stiffest(p - h, 1.3), nr.stiffest(p + h, 1.3)
        assert (e2 - e1) == pytest.approx(2 * h, rel=1e-6)
        assert np.log(n2 / n1) == pytest.approx((e2 - e1) / (nr.stiffest(p, 1.3)[0] + p), rel=1e-6)


def test_no_rest_near_the_horizon():
    """Even stuff that cannot be squeezed: exact inner solution, and never below 9/8 horizon radii however great the push."""
    for p in (0.01, 0.1, 1.0, 10.0, 1e3, 1e5):
        m, r, _ = nr.ball(p, nr.even)
        s = np.sqrt(1 - 2 * m / r)
        if p < 1e4:  # beyond, the digits of the edge are not enough
            assert (1 - s) / (3 * s - 1) == pytest.approx(p, rel=2e-4)
        assert r / (2 * m) > 9 / 8 and nr.slower(m, r) < 3
    assert r / (2 * m) == pytest.approx(9 / 8, rel=1e-5)


def test_neutrons_must_push():
    """Neutrons that do not push each other: 0.71 suns and 9.2 km, too little for the 2.08 +- 0.07 suns that was measured."""
    p, m, r, rest = nr.heaviest(nr.neutrons(), 1e-5, 1)
    unit = nr.M_N / (nr.HBAR / (nr.M_N * nr.C)) ** 3
    suns, km = nr.suns_and_km(m, r, unit)
    assert suns == pytest.approx(0.71, abs=0.003) and km == pytest.approx(9.16, abs=0.05)
    assert (2.08 - suns) / 0.07 > 15
    assert suns < 2.08 < nr.suns_and_km(*nr.heaviest(nr.stiffest, 0.1, 30)[1:3], nr.NUCLEI)[0]
    assert 1 - m / rest == pytest.approx(0.036, abs=0.001)
    light = nr.ball(1e-9, nr.neutrons())
    assert 0 < 1 - light[0] / light[2] < 1e-3  # hardly anything given: the particles' rest mass is the mass
    # weak gravity gives back Newton: a light ball of slow neutrons keeps M R^3 the same
    a, b = nr.ball(1e-10, nr.neutrons()), nr.ball(1e-9, nr.neutrons())
    assert a[0] * a[1] ** 3 == pytest.approx(b[0] * b[1] ** 3, rel=0.02)
