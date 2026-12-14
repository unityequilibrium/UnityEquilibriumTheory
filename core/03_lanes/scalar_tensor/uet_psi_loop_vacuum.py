"""Wave PM2 (core, scalar sector): does "only differences of vacuum energy act" remove the xi loop mass of psi?

Question: wave PM1 (uet_psi_loop_mass.py) found a natural floor for m_psi from a top-quark loop, 4.8e-6 eV x beta_s
(route B) and about 3.4e-6 eV x sqrt|xi_c| (xi part). The author chose on 2026-12-09 that only differences of
vacuum energy act; the core writes it as the parent action in unimodular (Henneaux-Teitelboim) form, wave UM1
(uet_unimodular_parent.py), with the action's own metric fixed. Does that form keep or remove each floor?

[AI derivation; core/05_tests/physics/test_uet_psi_loop_vacuum.py]
1. The xi part acts through the term F(psi) R / 2 in the psi equation: m_eff^2 = m2 - xi R at psi = 0 (kappa = 1).
   The psi-independent zero-point energy rho_v of the top quark (its CW value at psi = 0) enters only as a constant
   added to W, since in the action's metric the quark mass m_t s(psi) does not depend on xi.
2. GR (no Henneaux-Teitelboim pair, Lambda_HT = 0, H from the Friedmann constraint): R = rho_m + 4 W(0), so
   m_eff^2 = m2 - xi (rho_m + 4 lw); a constant c0 in W shifts m_eff^2 by -4 xi c0. With c0 = rho_v this is PM1's xi floor
   (scheme for mu in the action's frame: rho_v = 9 N_c m^4 / (96 pi^2) at mu = m, |dm| = 4.1e-6 eV sqrt|xi_c| for the top).
3. UM1: Lambda_HT is fixed by the N equation from the initial data, so c0 shifts Lambda_HT by -c0 and leaves H, R and
   m_eff^2 unchanged. R = rho_m + 4 (lw + Lambda_HT) = rho_m + 4 x (the measured vacuum energy). The xi floor becomes
   -4 xi_c kappa rho_Lambda, about (1e-33 eV)^2 xi_c: gone for every practical purpose.
4. The route-B part is the psi dependence of the zero-point energy, V(psi) = CW(m_t^2 s(psi)^2) - CW(m_t^2). It is a
   difference between values of psi, enters through W'(psi), and stays: the 4.8e-6 eV x beta_s floor is unchanged.
Frame (AI reading): UM1 fixes sqrt(-g) of the action's metric, the one matter couples to. If the Einstein-frame
determinant were fixed instead, rho_v / F^2 would depend on psi and the xi floor would return. The core's form is UM1.
Nearest known theory: unimodular gravity and the vacuum-energy sequester (Weinberg 1989; Kaloper and Padilla 2014
[recall]), which decouple constant vacuum energy from curvature but not field-dependent loop potentials. Not UET-distinct.
"""

from __future__ import annotations

import importlib.util
import math
import sys
from pathlib import Path

_LANE = Path(__file__).resolve().parent


def _load(name):
    spec = importlib.util.spec_from_file_location(name, _LANE / f"{name}.py")
    mod = sys.modules.setdefault(name, importlib.util.module_from_spec(spec))
    spec.loader.exec_module(mod)
    return mod


um = _load("uet_unimodular_parent")
vd = um.vd
pm = _load("uet_psi_loop_mass")


def meff2_from_lagrangian(model, h, lam_ht, rho_m0, rho_r0, a_=1.0, eps=1e-6):
    """-d(psi'')/d psi at psi = 0, psi' = 0, from the UM1 Lagrangian equations (general path)."""
    fa, fp = um._accel()
    args = lambda p: (a_, a_ * h, p, 0.0, lam_ht, model.xi, model.m2, model.lam, model.lambda_eff, rho_m0, rho_r0)  # noqa: E731
    return -(fp(*args(eps)) - fp(*args(-eps))) / (2 * eps)


def meff2_gr(model, rho_m0, rho_r0, a_=1.0):
    """GR: Lambda_HT = 0 and H from the Friedmann constraint with the full W (vacuum constant included)."""
    h = vd.h_from_constraint(model, 0.0, 0.0, rho_m0 / a_ ** 3, rho_r0 / a_ ** 4, 0.0, 0.0)
    return meff2_from_lagrangian(model, h, 0.0, rho_m0, rho_r0, a_)


def meff2_unimodular(model, h, rho_m0, rho_r0, a_=1.0):
    """UM1: Lambda_HT from the N equation for the given initial data (a, H, psi = 0, psi' = 0)."""
    lam_ht = um.lambda_from_data(model, a_, h, 0.0, 0.0, rho_m0, rho_r0)
    return meff2_from_lagrangian(model, h, lam_ht, rho_m0, rho_r0, a_)


def top_zero_point(m=pm.M_TOP_EV, n_c=3):
    """CW vacuum energy of a Dirac fermion at psi = 0, mu = m: 9 N_c m^4 / (96 pi^2) (eV^4)."""
    return pm.cw_potential(m * m, m, n_c)


def xi_floor_gr(xi_c=1.0, m=pm.M_TOP_EV, mbar=pm.M_REDUCED_PLANCK_EV):
    """|dm| (eV) from -4 xi_c kappa rho_v with rho_v the top zero-point energy (GR)."""
    return math.sqrt(4.0 * abs(xi_c) * top_zero_point(m) / mbar ** 2)


def xi_floor_unimodular(xi_c=1.0, rho_lambda_ev4=2.52e-47 * 1e36, mbar=pm.M_REDUCED_PLANCK_EV):
    """|dm| (eV) left in UM1: only the measured vacuum energy rho_Lambda enters R."""
    return math.sqrt(4.0 * abs(xi_c) * rho_lambda_ev4 / mbar ** 2)


def summary() -> dict:
    return {"rho_v_top_eV4": top_zero_point(), "xi_floor_gr_eV": xi_floor_gr(),
            "xi_floor_unimodular_eV": xi_floor_unimodular(),
            "beta_floor_T051_eV": pm.natural_floor(pm.BETA_S_T051, 0.0)}


if __name__ == "__main__":
    import json

    print(json.dumps(summary(), indent=2))
