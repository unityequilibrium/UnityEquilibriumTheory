"""Physics tests for wave HP1: the place a body holds (uet_held_place.py)."""

import importlib

import numpy as np
import pytest
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

pytestmark = pytest.mark.physics

hp = importlib.import_module("core.03_lanes.persistence.uet_held_place")


def test_edge_from_the_exact_metric():
    """Second route: the edge is where f = 1 - 2M/r - H^2 r^2 is largest (a clock at rest there needs no push)."""
    rng = np.random.default_rng(1)
    for _ in range(25):
        rho = 10 ** rng.uniform(-6, -2)
        M = 10 ** rng.uniform(-12, -1.1) / hp.rate(rho)
        H = hp.rate(rho)
        r = brentq(lambda r: 2 * M / r ** 2 - 2 * H * H * r, 1e-9 * hp.edge(M, rho), 10 * hp.edge(M, rho), xtol=1e-300, rtol=1e-14)
        assert hp.edge(M, rho) == pytest.approx(r, rel=1e-10)
        assert 4 / 3 * np.pi * r ** 3 == pytest.approx(hp.held_volume(M, rho), rel=1e-10)
        assert hp.radial_pull(0.99 * r, M, rho) < 0 < hp.radial_pull(1.01 * r, M, rho)


def test_the_pull_is_the_geodesic_of_the_metric():
    """r'' = -f'(r)/2 along any radial fall: (r')^2 + f(r) stays the same."""
    rho, M = 1e-3, 0.5
    H = hp.rate(rho)
    f = lambda r: 1 - 2 * M / r - H * H * r * r
    for r0, v0 in ((4.0, 0.3), (9.0, 0.0), (15.0, -0.1)):
        s = solve_ivp(lambda t, y: [y[1], hp.radial_pull(y[0], M, rho)], (0, 4), [r0, v0], rtol=1e-11, atol=1e-13)
        assert s.y[1] ** 2 + f(s.y[0]) == pytest.approx(v0 * v0 + f(r0), abs=1e-9)


def let_go(r, M, rho, T=60.0):
    near = lambda t, y: y[0] - 0.05 * r
    far = lambda t, y: y[0] - 20 * r
    near.terminal = far.terminal = True
    s = solve_ivp(lambda t, y: [y[1], hp.radial_pull(y[0], M, rho)], (0, T / hp.rate(rho)), [r, 0.0], events=(near, far), rtol=1e-10, atol=1e-13)
    return bool(s.t_events[0].size), bool(s.t_events[1].size)


def test_what_lay_in_the_lost_part_is_carried_off():
    rho, M = 2e-4, 1.0
    old, new = hp.edge(M, rho), hp.edge(0.8 * M, rho)
    assert new / old == pytest.approx(0.8 ** (1 / 3))
    for x in (0.1, 0.5, 0.9):
        r = new + x * (old - new)
        assert let_go(r, M, rho) == (True, False) and let_go(r, 0.8 * M, rho) == (False, True)
    assert let_go(0.98 * new, 0.8 * M, rho) == (True, False)


def test_share_held_is_the_speeding_up():
    """Second route: a'' got by differentiating a'^2 from the Friedmann equation, no rho + 3p used."""
    rng = np.random.default_rng(2)
    for _ in range(25):
        m, r, L = rng.uniform(0, 2, 3) + 0.05
        A2 = lambda a: 8 * np.pi / 3 * (m / a + r / a ** 2 + L * a * a)
        h = 1e-4
        acc = (A2(1 + h) - A2(1 - h)) / (4 * h)
        assert hp.speeding_up(m, r, L) == pytest.approx(acc, rel=1e-6, abs=1e-6)


def test_place_is_passed_on():
    """E of matter turned to light at a = 1 and taken up as matter at a = b: follow the held share by the Friedmann equation."""
    m0, L, E = 0.6, 0.7, 1e-3
    def share(a, rm, rr):                                                   # from the expansion alone
        A2 = lambda x: 8 * np.pi / 3 * (rm * (a / x) ** 3 + rr * (a / x) ** 4 + L) * x * x
        h = 1e-4 * a
        return 1 - (A2(a + h) - A2(a - h)) / (4 * h) / a / hp.rate(L) ** 2
    for b in (1.0001, 1.5, 2.0, 5.0):
        lost, way, gained = hp.passed_on(E, L, b)
        base = share(b, m0 / b ** 3, 0)
        before = share(b, (m0 - E) / b ** 3, E / b ** 4) - base             # light still on its way
        after = share(b, (m0 - E) / b ** 3 + E / b ** 4, 0) - base          # taken up
        assert before * b ** 3 == pytest.approx(way - lost, abs=1e-8)
        assert after * b ** 3 == pytest.approx(gained - lost, abs=1e-8)
    lost, _, gained = hp.passed_on(E, L, 1.0)
    assert gained == lost == pytest.approx(hp.held_volume(1.0, L) - hp.held_volume(1.0 - E, L))


def test_energy_past_the_horizon_is_heat_over_temperature():
    rho = 1e-3
    H = hp.rate(rho)
    miss = []
    for M in (1e-3 / H, 1e-4 / H, 1e-5 / H):
        E = 1e-3 * M
        r1, r2 = hp.cosmic_horizon(M, rho) / H, hp.cosmic_horizon(M - E, rho) / H
        for r, m in ((r1, M), (r2, M - E)):
            assert 1 - 2 * m / r - (H * r) ** 2 == pytest.approx(0, abs=1e-12)
        miss.append(abs(np.pi * (r2 - r1) * (r2 + r1) / (E * 2 * np.pi / H) - 1))
    assert miss[0] < 1e-2 and miss[0] / miss[1] == pytest.approx(10, rel=0.1)       # first order in M H


def test_one_joule_in_si():
    G, c, H0 = 6.6743e-11, 299792458.0, 67.4e3 / 3.0857e22
    rho = 0.685 * 3 * H0 ** 2 / (8 * np.pi * G)
    assert hp.held_volume(1 / c ** 2, rho) / 1e9 == pytest.approx(0.952, abs=0.002)
