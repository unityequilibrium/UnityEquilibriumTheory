"""Physics tests for wave KV1 (03_lanes/open_system/uet_horizon_ledger_scalar.py)."""

from __future__ import annotations

import importlib.util
import sys
from math import pi
from pathlib import Path

import numpy as np
import pytest
import sympy as sp
from scipy.integrate import solve_ivp

pytestmark = pytest.mark.physics
LANES = Path(__file__).resolve().parents[2] / "03_lanes"


def load(rel):
    name = Path(rel).stem
    spec = importlib.util.spec_from_file_location(name, LANES / rel)
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


hs = load("open_system/uet_horizon_ledger_scalar.py")
RNG = np.random.default_rng(13)


def ricci(metric, coords):
    n, gi = len(coords), metric.inv()
    gam = [[[sum(gi[i, m] * (sp.diff(metric[m, j], coords[k]) + sp.diff(metric[m, k], coords[j])
                             - sp.diff(metric[j, k], coords[m])) for m in range(n)) / 2
             for k in range(n)] for j in range(n)] for i in range(n)]

    def ric(j, k):
        out = 0
        for i in range(n):
            out += sp.diff(gam[i][j][k], coords[i]) - sp.diff(gam[i][j][i], coords[k])
            for m in range(n):
                out += gam[i][i][m] * gam[m][j][k] - gam[i][k][m] * gam[m][j][i]
        return out
    return ric


def test_rosen_ricci_and_the_null_null_equation_come_from_the_action():
    # variation of sqrt(-g) [F R / (2 kappa) - (dq)^2 / 2 - V] with respect to g^uu, on a metric with a free g_vv = e(u)
    u, v, x, y = sp.symbols("u v x y")
    a, b, F = [sp.Function(n, positive=True)(u) for n in ("a", "b", "F")]
    q, e, pot = [sp.Function(n)(u) for n in ("q", "e", "V")]
    kap = sp.symbols("kappa", positive=True)
    ric = ricci(sp.Matrix([[0, -1, 0, 0], [-1, 0, 0, 0], [0, 0, a**2, 0], [0, 0, 0, b**2]]), (u, v, x, y))
    r_uu = sp.simplify(ric(0, 0))
    assert sp.simplify(r_uu - hs.rosen_ricci(a, sp.diff(a, u, 2), b, sp.diff(b, u, 2))) == 0
    # g_vv = -2 e: g^uu = 2 e to first order. The determinant does not change, so V (and any Lambda) drops out.
    metric = sp.Matrix([[0, -1, 0, 0], [-1, -2 * e, 0, 0], [0, 0, a**2, 0], [0, 0, 0, b**2]])
    eps = sp.symbols("eps")
    metric = metric.subs(e, eps * e)
    ric2 = ricci(metric, (u, v, x, y))
    gi = metric.inv()
    scalar = sum(gi[i, j] * ric2(i, j) for i in range(4) for j in range(4))
    dens = sp.sqrt(sp.simplify(-metric.det())) * (F * scalar / (2 * kap) - gi[0, 0] * sp.diff(q, u) ** 2 / 2 - pot)
    first = sp.expand(sp.diff(sp.simplify(dens), eps).subs(eps, 0).doit())
    eq = sum((-1) ** n * sp.diff(sp.diff(first, sp.diff(e, u, n) if n else e), u, n) for n in range(3))
    want = (F * r_uu - sp.diff(F, u, 2) - kap * sp.diff(q, u) ** 2) * a * b / kap
    ratio = sp.simplify(sp.expand(eq.doit()) / want)
    assert ratio.is_number and ratio != 0


def profile(seed):
    r = np.random.default_rng(seed)
    c = r.uniform(0.02, 0.1, 3)
    p = r.uniform(0, 6, 3)
    w = r.uniform(0.5, 2, 3)
    g = lambda z: np.exp(-0.5 * ((z - 4) / 0.8) ** 2)  # noqa: E731

    def F(z):
        s, ds, d2 = np.sin(w[0] * z + p[0]), np.cos(w[0] * z + p[0]) * w[0], -np.sin(w[0] * z + p[0]) * w[0] ** 2
        e, de = g(z), -g(z) * (z - 4) / 0.64
        d2e = g(z) * (((z - 4) / 0.64) ** 2 - 1 / 0.64)
        return 1 + c[0] * e * s, c[0] * (de * s + e * ds), c[0] * (d2e * s + 2 * de * ds + e * d2)
    q = lambda z: c[1] * g(z) * np.array([np.cos(w[1] * z + p[1]), np.sin(w[2] * z)])  # noqa: E731
    t = lambda z: c[2] ** 2 * g(z)  # noqa: E731
    s = lambda z: (c[2] * g(z)) ** 2  # noqa: E731
    return F, q, t, s


@pytest.mark.parametrize("seed", range(20))
def test_rate_of_f_times_area_follows_from_the_jordan_raychaudhuri_equation(seed):
    F, q, t, s = profile(seed)
    kap = 0.5 + 0.1 * seed
    lam = RNG.uniform(2, 6)
    f, df, d2f = F(lam)
    theta = RNG.normal() * 0.3
    dq = q(lam)
    r_kk = (d2f + kap * (t(lam) + dq @ dq)) / f
    dtheta = -0.5 * theta**2 - s(lam) - r_kk
    want = dtheta + d2f / f - (df / f) ** 2
    assert hs.theta_rate(theta + df / f, df, f, s(lam), t(lam), dq, kap) == pytest.approx(want, rel=1e-10, abs=1e-14)


@pytest.mark.parametrize("seed", range(8))
def test_ledger_with_f_times_area(seed):
    F, q, t, s = profile(seed)
    err = []
    for amp in (1.0, 0.5, 0.25):
        def Fa(z, amp=amp):
            f, df, d2 = F(z)
            return 1 + amp * (f - 1), amp * df, amp * d2
        args = (Fa, lambda z, amp=amp: amp * q(z), lambda z, amp=amp: amp**2 * t(z), lambda z, amp=amp: amp**2 * s(z), 0.7, 12.0)
        area, fa = hs.evolve(*args)
        assert fa > 1.0
        err.append(abs(np.log(fa) / hs.ledger_growth(*args) - 1))
    assert err[2] < 6e-3 and err[2] < 0.4 * err[0]  # first order in the perturbation


def test_area_alone_can_fall_while_f_times_area_grows():
    def F(z):
        x = np.tanh(z - 4)
        return 1.1 + 0.1 * x, 0.1 * (1 - x * x), -0.2 * x * (1 - x * x)
    area, fa = hs.evolve(F, lambda z: np.array([0.05 * np.exp(-((z - 4) ** 2))]), lambda z: 0.0, lambda z: 0.0, 0.7, 14.0)
    assert area < 0.95 and fa > 1.0


def test_same_growth_in_the_einstein_frame():
    F, q, t, s = profile(3)
    kap, end = 0.7, 12.0
    _, fa = hs.evolve(F, q, t, s, kap, end)

    def rhs(lam, y):  # theta_E with d lam_E = F d lam; R^E_kk = kappa (T + K q'q') / F^3, area element F a
        f, df, _ = F(lam)
        dq = q(lam)
        src = (kap * (t(lam) + dq @ dq + 1.5 * df * df / (f * kap)) / f + s(lam)) / f**2
        return [f * (-0.5 * y[0] ** 2 - src), f * y[0]]
    sol = solve_ivp(rhs, (end, 0), [0.0, 0.0], method="DOP853", rtol=1e-11, atol=1e-16, max_step=end / 800)
    assert fa == pytest.approx(float(np.exp(-sol.y[1, -1])), rel=1e-8)


def test_conformal_change_of_the_null_ricci_component():
    # R^E_kk = R_kk - (ln F)'' + (1/2) (ln F)'^2 for Rosen waves, where k = d/du stays null
    u, v, x, y = sp.symbols("u v x y")
    a, b, F = [sp.Function(n)(u) for n in ("a", "b", "F")]
    base = sp.Matrix([[0, -1, 0, 0], [-1, 0, 0, 0], [0, 0, a**2, 0], [0, 0, 0, b**2]])
    lhs = ricci(F * base, (u, v, x, y))(0, 0)
    lnf = sp.log(F)
    rhs = ricci(base, (u, v, x, y))(0, 0) - sp.diff(lnf, u, 2) + sp.diff(lnf, u) ** 2 / 2
    assert sp.simplify(lhs - rhs) == 0


@pytest.mark.parametrize("m", [0.5, 1.0, 2.0])
@pytest.mark.parametrize("c", [0.0, 0.3, -0.2])
def test_horizon_temperature_does_not_depend_on_the_frame(m, c):
    f = lambda r: 1 - 2 * m / r  # noqa: E731
    got = hs.surface_gravity(f, lambda r: 1 + c * (m / r) ** 2, 2 * m)
    assert got == pytest.approx(1 / (4 * m), rel=2e-3)


def test_card_v2_kinetic_metric_is_the_one_in_the_ledger():
    v2 = load("scalar_tensor/uet_card_v2.py")
    ve = load("scalar_tensor/uet_card_v2_einstein.py")
    names = [n for n in dir(v2) if n[0].isupper()]
    card_cls = next(getattr(v2, n) for n in names if hasattr(getattr(v2, n), "J") and isinstance(getattr(v2, n), type))
    fields = card_cls.__dataclass_fields__
    card = card_cls(**{k: 0.1 * (i + 1) for i, k in enumerate(fields)})
    q = np.array([1.3, 0.4, -0.2])
    dq = np.array([0.02, -0.05, 0.03])
    X = q[1] ** 2 + q[2] ** 2
    F = card.F(q[0], X)
    dF = 2 * card.xi_phi * q[0] * dq[0] + 2 * card.xi_chi * (q[1] * dq[1] + q[2] * dq[2])
    assert F * (dq @ ve.field_metric(card, q) @ dq) == pytest.approx(hs.kinetic_flux(dq, dF, F, 1.0), rel=1e-12)


def test_heat_of_matter_gives_two_pi_lambda_flux():
    g = 1e-6
    kap = 8 * pi * g
    t = lambda z: np.exp(-0.5 * ((z - 4) / 0.5) ** 2)  # noqa: E731
    area, fa = hs.evolve(lambda z: (1.0, 0.0, 0.0), lambda z: np.zeros(1), t, lambda z: 0.0, kap, 10.0)
    boost = np.trapezoid(np.linspace(0, 10, 20001) * t(np.linspace(0, 10, 20001)), np.linspace(0, 10, 20001))
    assert area == fa
    assert hs.area_entropy_quantum(fa - 1, g) == pytest.approx(2 * pi * boost, rel=1e-3)
