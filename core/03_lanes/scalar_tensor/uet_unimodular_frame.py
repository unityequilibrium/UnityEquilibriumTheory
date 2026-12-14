"""Wave PM3 (core, scalar sector): which metric's determinant must the unimodular constraint fix?

Question: wave PM2 (uet_psi_loop_vacuum.py) found that the core's unimodular form UM1, which fixes sqrt(-g) of the
action's metric (the one matter couples to), removes the xi loop floor of m_psi. Had the Einstein-frame determinant
been fixed, the floor would return. Does the author's choice of 2026-12-09 ("only differences of vacuum energy act;
the constant part is not real") decide between the two?

[AI derivation; core/05_tests/physics/test_uet_unimodular_frame.py]
1. A constant vacuum energy rho_v of matter fields sits in the matter action as -rho_v sqrt(-g_J): it is a constant
   per unit volume of the metric g_J that matter couples to (route B: one metric for all species; masses m s(psi)).
2. The Henneaux-Teitelboim term -Lambda (sqrt(-g_X) - d tau) fixes the volume of a metric g_X. The constant drops out
   of every equation only if rho_v multiplies that same volume, so that Lambda can absorb it.
3. With g_E = F g_J, sqrt(-g_E) = F^2 sqrt(-g_J). Fixing g_E (variant E): rho_v sqrt(-g_J) = rho_v F^-2 sqrt(-g_E),
   a psi-dependent potential, so the constant pushes on psi. In minisuperspace (UM1 Lagrangian with
   -Lambda (N a^3 F^2 - taudot)): d m_eff^2 / d c0 = -4 xi at psi = 0, exactly the GR value, while UM1 gives 0.
4. Therefore the author's principle selects UM1: the fixed volume is the matter metric's. Any frame may be used to
   compute (the author books the ledger in the Einstein frame, 2026-12-09); in Einstein variables the same constraint
   reads sqrt(-g_E) = F^2 x (fixed density). The frame of bookkeeping and the frame of the constraint are different
   questions.
Limits: the argument needs one matter metric. If species coupled to different metrics no single fixed volume would
remove every constant (route B has one). Gravitons' own zero-point energy is not treated.
Nearest known theory: unimodular gravity in scalar-tensor theories, where the frame of the unimodular condition is
known to be physical (e.g. Jordan vs Einstein unimodular constraints are inequivalent) [recall]. Not UET-distinct.
"""

from __future__ import annotations

import importlib.util
import sys
from functools import lru_cache
from pathlib import Path

import sympy as sp

_LANE = Path(__file__).resolve().parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, _LANE / f"{name}.py")
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


um = _load("uet_unimodular_parent")
t, N, a, psi, tau, Lam = um.t, um.N, um.a, um.psi, um.tau, um.Lam
xi, m2, lam, lw, rm0, rr0 = um.xi, um.m2, um.lam, um.lw, um.rm0, um.rr0

LAGRANGIANS = {
    "matter_metric": um.L,
    "einstein_metric": um.L + Lam * N * a ** 3 - Lam * N * a ** 3 * um.F_ ** 2,
}


def _el(L, q):
    if q is N or q is Lam:
        return -L.diff(q)
    return sp.diff(L.diff(q.diff(t)), t) - L.diff(q)


@lru_cache(maxsize=None)
def meff2_expression(variant):
    """Exact m_eff^2 = -d psi''/d psi at psi = 0, psi' = 0, with Lambda fixed by the N equation (N = 1), for given a, H."""
    L = LAGRANGIANS[variant]
    A2, P2, A1, P1, A0, P0, LL, H = sp.symbols("A2 P2 A1 P1 A0 P0 LL H")
    rep2 = {a.diff(t, 2): A2, psi.diff(t, 2): P2}
    rep1 = {a.diff(t): A1, psi.diff(t): P1}
    rep0 = {a: A0, psi: P0, Lam: LL}
    eqs = [(_el(L, q).subs(N, 1).doit()).subs(rep2).subs(rep1).subs(rep0) for q in (a, psi)]
    sol = sp.solve(eqs, [A2, P2], dict=True)[0]
    cons = (_el(L, N).subs(N, 1).doit()).subs(rep1).subs(rep0)
    lam_sol = sp.solve(cons, LL)[0]
    p2 = sol[P2].subs(LL, lam_sol)
    meff = -sp.diff(p2, P0).subs({P0: 0, P1: 0}).subs(A1, A0 * H)
    return sp.simplify(meff), (A0, H)


def dmeff2_dc0(variant):
    """d m_eff^2 / d (constant in W): the response of the psi mass to a constant vacuum energy at fixed (a, H)."""
    expr, _ = meff2_expression(variant)
    return sp.simplify(sp.diff(expr, lw))


if __name__ == "__main__":
    for v in LAGRANGIANS:
        print(v, "m_eff^2 =", meff2_expression(v)[0], " d/dc0 =", dmeff2_dc0(v))
