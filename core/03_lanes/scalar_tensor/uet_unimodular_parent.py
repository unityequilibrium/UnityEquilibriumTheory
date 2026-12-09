"""Wave UM1 (topics 0.12 and 0.26): the parent action in unimodular (Henneaux-Teitelboim) form.

Question (author, chat 2026-12-09, plan LAMBDA_LINE_PLAN_2026-12-09.md approved with "คำนวณเลยทั้งหมด"): wave VD1
found an integration constant C in the trace-free equations of the parent action and read it as Lambda. Can the
parent action be written so that Lambda is a constant of motion by an equation, not by that reading, and is it the
same C?

Established model used: Henneaux & Teitelboim 1989 (Phys. Lett. B 222, 195 [recall]): add -Lambda(x) (sqrt(-g) -
d_mu tau^mu) to the action. Varying tau gives d_mu Lambda = 0; varying Lambda gives sqrt(-g) = d_mu tau^mu, so tau^0
is the four-volume ("cosmic time") and Lambda is its conjugate. Unimodular gravity: Weinberg 1989; Ellis et al.
2011 [recall].

[AI derivation; checked in core/05_tests/physics/test_unimodular_parent.py]
Minisuperspace of the parent action (kappa = 1, as wave C1) with lapse N, a fluid of fixed equation of state for
matter and radiation, and the Henneaux-Teitelboim pair (tau, Lambda):
  L = -3 F a adot^2 / N - 3 a^2 adot F' psidot / N + a^3 psidot^2 / (2N) - N a^3 (W + rho_m0 a^-3 + rho_r0 a^-4)
      - Lambda (N a^3 - taudot).
1. tau equation: d Lambda / dt = 0. Lambda equation: d tau / dt = N a^3.
2. N equation (N = 1): 3 F H^2 + 3 H F' psidot = psidot^2/2 + W + rho + Lambda, i.e. Lambda equals VD1's C.
3. The a and psi equations, solved independently from L (sympy), give the same H(N) as VD1's trace-free rates.
4. A constant c0 added to W never changes the history: the N equation fixes W + Lambda from the initial data,
   so Lambda shifts by -c0 (only differences of vacuum energy act, the author's choice of 2026-12-09).

What this does NOT fix: the value of Lambda (an initial datum here, the 4 pi count elsewhere); the quantum pair
(Lambda, tau), whose uncertainty gives Sorkin's fluctuating Lambda [recall] and is left as a question for the author.
Not UET-distinct: unimodular gravity applied to the parent action.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np
import sympy as sp

_LANE = Path(__file__).resolve().parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, _LANE / f"{name}.py")
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


vd = _load("uet_vacuum_differences")

t = sp.symbols("t")
N = sp.Function("N")(t)
a = sp.Function("a")(t)
psi = sp.Function("psi")(t)
tau = sp.Function("tau")(t)
Lam = sp.Function("Lam")(t)
xi, m2, lam, lw, rm0, rr0 = sp.symbols("xi m2 lam lambda_w rho_m0 rho_r0", real=True)
F_ = 1 + xi * psi ** 2
W_ = lw + m2 * psi ** 2 / 2 + lam * psi ** 4 / 4
L = (-3 * F_ * a * a.diff(t) ** 2 / N - 3 * a ** 2 * a.diff(t) * sp.diff(F_, psi) * psi.diff(t) / N
     + a ** 3 * psi.diff(t) ** 2 / (2 * N) - N * a ** 3 * (W_ + rm0 * a ** -3 + rr0 * a ** -4)
     - Lam * (N * a ** 3 - tau.diff(t)))


def euler_lagrange(q):
    return sp.diff(L.diff(q.diff(t)), t) - L.diff(q) if q is not N and q is not Lam else -L.diff(q)


@lru_cache(maxsize=1)
def equations():
    """Returns dict of the five equations with N = 1 substituted."""
    out = {}
    for name, q in (("a", a), ("psi", psi), ("tau", tau), ("N", N), ("Lam", Lam)):
        e = euler_lagrange(q).subs(N, 1).doit()
        out[name] = sp.simplify(e)
    return out


@lru_cache(maxsize=1)
def _accel():
    """Lambdified (a'', psi'') from the a and psi equations, in terms of (a, a', psi, psi', Lam, params)."""
    eq = equations()
    A2, P2, A1, P1, A0, P0, LL = sp.symbols("A2 P2 A1 P1 A0 P0 LL")
    rep = {a.diff(t, 2): A2, psi.diff(t, 2): P2}
    rep1 = {a.diff(t): A1, psi.diff(t): P1}
    rep0 = {a: A0, psi: P0, Lam: LL}
    e1 = eq["a"].subs(rep).subs(rep1).subs(rep0)
    e2 = eq["psi"].subs(rep).subs(rep1).subs(rep0)
    sol = sp.solve([e1, e2], [A2, P2], dict=True)[0]
    args = (A0, A1, P0, P1, LL, xi, m2, lam, lw, rm0, rr0)
    return sp.lambdify(args, sol[A2], "math"), sp.lambdify(args, sol[P2], "math")


@lru_cache(maxsize=1)
def _constraint():
    """Lambdified value of Lambda from the N equation: Lambda = 3 F H^2 + 3 H F' psidot - psidot^2/2 - W - rho."""
    eq = equations()
    A1, P1, A0, P0, LL = sp.symbols("A1 P1 A0 P0 LL")
    e = eq["N"].subs({a.diff(t): A1, psi.diff(t): P1}).subs({a: A0, psi: P0, Lam: LL})
    sol = sp.solve(e, LL)[0]
    return sp.lambdify((A0, A1, P0, P1, xi, m2, lam, lw, rm0, rr0), sol, "math")


def lambda_from_data(m, a_, h, psi_, pi, rho_m0, rho_r0):
    return _constraint()(a_, a_ * h, psi_, pi, m.xi, m.m2, m.lam, m.lambda_eff, rho_m0, rho_r0)


def ht_rates(m, y, lam_ht, rho_m0, rho_r0):
    """d/dN of (a, H, psi, pi) from the Lagrangian equations (N = ln a, so a = e^N is carried for checking)."""
    a_, h, psi_, pi = y
    fa, fp = _accel()
    args = (a_, a_ * h, psi_, pi, lam_ht, m.xi, m.m2, m.lam, m.lambda_eff, rho_m0, rho_r0)
    addot, psiddot = fa(*args), fp(*args)
    hdot = addot / a_ - h * h
    return np.array([a_ * h, hdot, pi, psiddot]) / h


def integrate_ht(m, a0, h0, psi0, pi0, n_i, n_f, steps, rho_m0, rho_r0, lam_ht=None):
    """RK4 in N; Lambda fixed by the N equation from the initial data unless given."""
    if lam_ht is None:
        lam_ht = lambda_from_data(m, a0, h0, psi0, pi0, rho_m0, rho_r0)
    grid = np.linspace(n_i, n_f, steps + 1)
    dn = grid[1] - grid[0]
    y = np.array([a0, h0, psi0, pi0], dtype=float)
    ys = [y.copy()]
    f = lambda yy: ht_rates(m, yy, lam_ht, rho_m0, rho_r0)
    for _ in range(steps):
        k1 = f(y)
        k2 = f(y + dn / 2 * k1)
        k3 = f(y + dn / 2 * k2)
        k4 = f(y + dn * k3)
        y = y + dn / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        ys.append(y.copy())
    return grid, np.array(ys), lam_ht


def report() -> dict:
    m = vd.Model(lambda_eff=2.2, m2=1.0, lam=0.0, xi=0.02)
    n_i = 0.0
    a0, psi0, pi0, rr = 1.0, 0.5, 0.1, 0.1
    h0 = vd.h_from_constraint(m, psi0, pi0, 1.0, rr, 0.0, 0.0)
    _, ys, lam_ht = integrate_ht(m, a0, h0, psi0, pi0, n_i, 1.0, 800, 1.0, rr)
    c_vd1 = vd.constant_c(m, [h0, psi0, pi0, rr, 0.0], 1.0)
    return {"lambda_ht": lam_ht, "c_vd1": c_vd1, "H_end": float(ys[-1, 1])}


if __name__ == "__main__":  # pragma: no cover
    print(report())
