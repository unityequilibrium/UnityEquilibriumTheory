"""Physics tests of wave GT1: the gravity of the energy a galaxy writes out."""

from __future__ import annotations

import importlib
import math
import random

import pytest
import sympy as sp

pytestmark = pytest.mark.physics

m = importlib.import_module("core.03_lanes.open_system.uet_trace_energy_budget")


def _christoffel(g, x):
    inv = g.inv()
    n = len(x)
    return [[[sp.simplify(sum(inv[a, d] * (sp.diff(g[d, b], x[c]) + sp.diff(g[d, c], x[b]) - sp.diff(g[b, c], x[d]))
                              for d in range(n)) / 2) for c in range(n)] for b in range(n)] for a in range(n)]


@pytest.fixture(scope="module")
def vaidya():
    u, r, th, ph = sp.symbols("u r theta phi", positive=True)
    M = sp.Function("M")(u)
    g = sp.Matrix([[-(1 - 2 * M / r), -1, 0, 0], [-1, 0, 0, 0], [0, 0, r**2, 0], [0, 0, 0, r**2 * sp.sin(th) ** 2]])
    x = (u, r, th, ph)
    return x, M, g, _christoffel(g, x)


def test_vaidya_is_outgoing_null_dust(vaidya) -> None:
    x, M, g, Gam = vaidya
    n = 4
    R = sp.zeros(4)
    for b in range(n):
        for c in range(n):
            R[b, c] = sp.simplify(sum(sp.diff(Gam[a][b][c], x[a]) - sp.diff(Gam[a][b][a], x[c])
                                      + sum(Gam[a][a][d] * Gam[d][b][c] - Gam[a][c][d] * Gam[d][b][a]
                                            for d in range(n)) for a in range(n)))
    expected = sp.zeros(4)
    expected[0, 0] = -2 * sp.diff(M, x[0]) / x[1] ** 2  # = 8 pi T_uu with L = -dM/du, T_uu = L/(4 pi r^2)
    assert sp.simplify(R - expected) == sp.zeros(4)


def test_static_observer_acceleration_and_its_weak_limit(vaidya) -> None:
    x, M, g, Gam = vaidya
    u, r = x[0], x[1]
    f = 1 - 2 * M / r
    U = [1 / sp.sqrt(f), 0, 0, 0]
    a = [sp.simplify(U[0] * (sp.diff(U[i], u) if i == 0 else 0) + Gam[i][0][0] * U[0] ** 2) for i in range(4)]
    norm2 = sp.simplify(sum(g[i, j] * a[i] * a[j] for i in range(4) for j in range(4)))
    L, m0, e = sp.symbols("L m0 e", positive=True)
    mdot = sp.Derivative(M, u)
    exact = (M / r**2 - mdot / (r * f)) / sp.sqrt(f)
    assert sp.simplify(norm2 - exact**2) == 0
    # weak field: M(u) = m0 + L r at the fixed time when the source mass is m0, dM/du = -L; keep first order in e
    weak = exact.subs(mdot, -e * L).subs(M, e * (m0 + L * r))
    first = sp.simplify(sp.series(weak, e, 0, 2).removeO().coeff(e, 1))
    assert sp.simplify(first - (m0 / r**2 + 2 * L / r)) == 0


@pytest.mark.parametrize("seed", range(20))
def test_closed_speed_equals_summed_shells_and_vaidya(seed) -> None:
    rng = random.Random(seed)
    L, r, beta = 10 ** rng.uniform(33, 46), 10 ** rng.uniform(19, 21.5), rng.uniform(0.001, 1.0)
    v2 = m.flat_speed(L, beta) ** 2
    assert math.isclose(m.shell_acceleration(L, r, beta, 50, 0.0) * r, v2, rel_tol=1e-10)
    light = m.flat_speed(L, 1.0) ** 2
    assert math.isclose(light, 2 * m.G * L / m.C**3, rel_tol=1e-12)  # Vaidya 2 L / r in SI
    assert math.isclose(m.flat_speed(m.required_power(2e5, beta), beta), 2e5, rel_tol=1e-12)


def test_curve_is_flat_only_for_a_steady_outflow() -> None:
    L = 1e40
    speeds = [math.sqrt(m.shell_acceleration(L, r, 1.0, 400, 0.0) * r) for r in (1e19, 1e20, 1e21)]
    assert max(speeds) / min(speeds) - 1 < 1e-9
    inner = 1e20  # outflow only beyond r_in: not flat, V^2 = V0^2 (1 - r_in/r)
    for r in (2e20, 5e20):
        v2 = m.shell_acceleration(L, r, 1.0, 400, inner) * r
        assert math.isclose(v2, m.flat_speed(L) ** 2 * (1 - inner / r), rel_tol=1e-9)


@pytest.mark.parametrize("beta", [1.0, 0.3, 0.01])
def test_exhaustion_time_is_the_crossing_time(beta) -> None:
    for V, R in ((5e4, 1e20), (2.8e5, 1.4e21)):
        assert math.isclose(m.exhaustion_time(V, R, beta), R * (1 + beta**2) / (beta * m.C), rel_tol=1e-12)
        orbits = m.exhaustion_time(V, R, beta) / (2 * math.pi * R / V)
        assert math.isclose(orbits, m.orbits_before_exhaustion(V, beta), rel_tol=1e-12)
        if beta * m.C > V:
            assert orbits < (1 + beta**2) / (2 * math.pi)


def test_kept_trace_bound_is_never_beaten() -> None:
    rng = random.Random(3)
    for _ in range(2000):
        eps = rng.uniform(0, 0.9)
        pr, pt = rng.uniform(-1, 1), rng.uniform(-1, 1)  # dominant energy condition |p_i| <= rho
        factor = 1 + pr + 2 * pt
        ratio = (1 - eps + factor * eps) / (1 - eps)
        assert ratio <= m.max_mass_ratio(eps, 4.0) + 1e-12
        if abs(pr + 2 * pt - 1) < 1e-2:  # trace-free stress (radiation), any anisotropy
            assert ratio <= m.max_mass_ratio(eps, 2.0) + 2e-2 * eps / (1 - eps)
    for D in (1.5, 3.0, 8.0):
        assert math.isclose(m.max_mass_ratio(m.required_fraction(D)), D, rel_tol=1e-12)


def test_nuclear_energy_is_far_too_small_for_the_listed_galaxies() -> None:
    eps = m.hydrogen_to_helium_fraction()
    assert 0.0070 < eps < 0.0072
    for name in m.SPARC_SCALE:
        for ml in (0.2, 0.5, 1.0):  # scanned, not known
            for gas in (1.0, 1.5):
                v, factor, t, ratio = m.scale_row(name, ml, gas)
                assert factor > 1e8
                assert ratio > m.max_mass_ratio(eps, 4.0)
                assert t < 1e6 * 3.156e7
