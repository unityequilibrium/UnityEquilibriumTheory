"""Wave ME1 (core, matter sector): can route B shift the electron mass at recombination by the 1% that CMB + BAO fits prefer?

Question: DESI DR2 fits prefer m_e(rec)/m_e(0) = 1.0101 +- 0.0046 (2504.09136); ACT DR6 + DESI DR2 1.0081 +- 0.0046
(2508.09025); other Planck likelihoods give -0.006 to -0.0095 (2508.19081). In route B every fermion mass carries s(psi)
with one linear coupling beta_s, bounded by MICROSCOPE (T051: beta_s <= 8.8e-6). How large can Delta ln m_e between
recombination and today be?

[AI derivation; core/05_tests/physics/test_uet_me_recombination.py]
1. Route B: Delta ln m_e = beta_s Delta psi / M (M the reduced Planck mass; s = exp(beta_s psi / M)). The quadratic
   term of s is beta_s^2 (< 1e-10): the field's quadratic-coupling route (2405.10358: d_me^(2) ~ 1.45 with a
   near-Planckian field) is not available. The xi_c coupling is universal (every mass times F^(-1/2)), so it leaves
   m_e / m_p and m_e / Lambda_QCD unchanged: it acts as a change of G, not of m_e (AI reading, standard frame change).
2. Field excursion: with V >= 0, psi_dot^2 / 2 <= rho_psi = 3 Omega_psi H^2 M^2, so |d psi / dN| <= sqrt(6 Omega_psi) M
   (N = ln a). Between recombination (z about 1090) and today Delta N = ln(1 + z), so
   |Delta psi| <= sqrt(6 Omega_max) M ln(1 + z): at most 17.1 M even if psi carried all the energy (kination saturates it).
3. Hence |Delta ln m_e| <= beta_s sqrt(6 Omega_max) ln(1 + z) = 1.5e-4 at the T051 bound (Omega_max = 1).
   m_e / m_p moves with charge 1 - Q_p = 0.696 of that (NP3), so it is also below 1.1e-4.
Result: route B fixes m_e(rec)/m_e(0) = 1 to within 1.5e-4, about 70 times below the shift the DESI fit prefers.
Nearest known theory: linear dilaton couplings under equivalence-principle bounds; varying-m_e cosmology (Hart & Chluba
2018 [recall]; Baryakhtar, Simon & Weiner 2024). Not UET-distinct as a mechanism; what is fixed by route B is that the
linear coupling is the only one acting on m_e, so the field's escape through quadratic couplings is closed.
"""

from __future__ import annotations

import importlib
import math

import numpy as np
from scipy.integrate import solve_ivp

BETA_S_T051 = 8.8e-6
Z_REC = 1090.0  # [recall]


def max_dpsi(omega_max=1.0, z=Z_REC):
    """Largest |Delta psi| / M from recombination to today for a field with V >= 0 and Omega_psi <= omega_max."""
    return math.sqrt(6.0 * omega_max) * math.log1p(z)


def max_dln_me(beta_s=BETA_S_T051, omega_max=1.0, z=Z_REC):
    return beta_s * max_dpsi(omega_max, z)


def max_dln_me_over_mp(beta_s=BETA_S_T051, omega_max=1.0, z=Z_REC):
    mu = importlib.import_module("core.03_lanes.scalar_tensor.uet_mu_route_b")
    return abs(mu.mu_charge()) * max_dln_me(beta_s, omega_max, z)


def evolve(v, dv, psi0, dpsi0, n_span, rho_m0=0.3, rho_r0=9e-5, rtol=1e-10):
    """Scalar psi with potential v(psi) >= 0 in a matter + radiation background, M = 1, N = ln a (a = 1 today).

    State (psi, psi_N). H^2 = (rho_bg + V) / (3 - psi_N^2 / 2); psi_NN = -(3 + H_N/H) psi_N - V'/H^2, with
    H_N/H = -(3/2)(rho_m + 4/3 rho_r + psi_N^2 H^2) / (3 H^2). Returns (N, psi, psi_N, Omega_psi).
    """
    def rhs(n, y):
        psi, p = y
        rho_bg = rho_m0 * math.exp(-3 * n) + rho_r0 * math.exp(-4 * n)
        h2 = (rho_bg + v(psi)) / (3.0 - p * p / 2.0)
        hn_h = -1.5 * (rho_m0 * math.exp(-3 * n) + 4.0 / 3.0 * rho_r0 * math.exp(-4 * n) + p * p * h2) / (3.0 * h2)
        return [p, -(3.0 + hn_h) * p - dv(psi) / h2]

    sol = solve_ivp(rhs, n_span, [psi0, dpsi0], rtol=rtol, atol=1e-12, dense_output=True, max_step=0.01)
    n = sol.t
    psi, p = sol.y
    rho_bg = rho_m0 * np.exp(-3 * n) + rho_r0 * np.exp(-4 * n)
    vv = np.array([v(x) for x in psi])
    h2 = (rho_bg + vv) / (3.0 - p * p / 2.0)
    omega = (p * p * h2 / 2.0 + vv) / (3.0 * h2)
    return n, psi, p, omega


def summary() -> dict:
    return {"max_dpsi_M": max_dpsi(), "max_dln_me": max_dln_me(), "max_dln_me_over_mp": max_dln_me_over_mp(),
            "desi_shift": 0.0101, "ratio_desi_to_bound": 0.0101 / max_dln_me()}


if __name__ == "__main__":
    import json

    print(json.dumps(summary(), indent=2))
