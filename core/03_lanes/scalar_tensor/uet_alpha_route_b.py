"""Wave AR1 (core, matter sector): how alpha moves with psi in route B, next to mu and X_q, and what an alpha-only clock sees.

Question: in route B (Theory Card 1b) psi scales the fermion masses by s(psi) and the gauge couplings are held at a high
scale (AI reading, as in NP1/NP2). Low-energy alpha then moves through the charged-fermion thresholds. How large is
d ln alpha / d ln s, how does it compare with the mu = m_p/m_e charge of NP3 and the X_q = m_q/Lambda_QCD charge, and
what does the Yb+ E3/E2 clock ratio (sensitive to alpha only) respond?

[AI derivation; core/05_tests/physics/test_alpha_route_b.py]
1. One-loop QED with decoupling: 1/alpha(0) = 1/alpha_UV + (2/3pi) sum_f N_c Q_f^2 ln(mu_UV / M_f), M_f the threshold of
   fermion f. Holding alpha_UV and mu_UV fixed: d ln alpha(0)/d ln s = (2 alpha/3pi) sum_f N_c Q_f^2 w_f, w_f = d ln M_f/d ln s.
2. Leptons and c, b, t: thresholds are their masses, w = 1; sum N_c Q^2 = 3 + 4/3 + 1/3 + 4/3 = 6.
3. u, d, s do not screen at their own mass: below about 1 GeV the screening is by hadrons. AI range for their weight:
   w = 2/9 (hadron masses follow Lambda_3, NP1), 11/18 (pion-like, sqrt(m_q Lambda_3)) and 1 (quark masses, NP2's value);
   their sum N_c Q^2 = 2. So q_alpha = (2 alpha/3pi)(6 + 2 w_light) = 0.00998 to 0.01239.
4. X_q = m_q / Lambda_3 has charge 1 - 2/9 = 7/9 (NP1). mu has charge Q_p - 1 = -0.696 (NP3).
   Ratio q_alpha / q_mu = -0.0143 to -0.0178: per unit shift, mu moves 56 to 70 times more than alpha, opposite in sign.
5. Yb+ E3/E2 ratio: d ln R/dt = K d ln alpha/dt with K = -6.95 (Lange et al. 2021, sensitivity difference E3 - E2).
   In route B: d ln R/dt = K q_alpha d ln s/dt; mu and X_q drop out of this ratio.
Not included: the W boson and Higgs vev (gauge sector taken as given, so the W threshold does not move); two-loop QED and
the electromagnetic part of hadron masses. Masses enter only the numeric route; q_alpha itself depends only on alpha(0).
Nearest known theory: coupled variation of constants with a dilaton or in unified models (Damour and Donoghue 2010;
Calmet and Fritzsch 2002; Langacker, Segre and Strassler 2002), where the alpha:mu ratio is model dependent. Here it is
fixed by route B's mass scaling. Not UET-distinct while every measured drift is zero.
"""

from __future__ import annotations

import importlib
import math

ALPHA_0 = 1.0 / 137.035999  # [recall] CODATA
K_E3_E2 = -6.95  # Lange et al. 2021 (LANGE2021_CLOCK_ALPHA_DRIFT): sensitivity of nu_E3/nu_E2 to alpha
HEAVY_NQ2 = 3.0 + 4.0 / 3.0 + 1.0 / 3.0 + 4.0 / 3.0  # e, mu, tau, c, b, t
LIGHT_NQ2 = 4.0 / 3.0 + 1.0 / 3.0 + 1.0 / 3.0  # u, d, s
W_LIGHT = {"hadron_lambda3": 2.0 / 9.0, "pion_like": 11.0 / 18.0, "quark_mass": 1.0}

# Fermions (N_c, Q^2, threshold mass in MeV, light?) for the numeric route only. [recall] PDG-level values.
FERMIONS = [(1, 1.0, 0.511, False), (1, 1.0, 105.66, False), (1, 1.0, 1776.9, False),
            (3, 4 / 9, 2.2, True), (3, 1 / 9, 4.7, True), (3, 1 / 9, 93.0, True),
            (3, 4 / 9, 1270.0, False), (3, 1 / 9, 4180.0, False), (3, 4 / 9, 172.7e3, False)]


def alpha_charge(w_light=1.0, alpha=ALPHA_0):
    """q_alpha = d ln alpha(0) / d ln s = (2 alpha / 3 pi)(6 + 2 w_light)."""
    return 2.0 * alpha / (3.0 * math.pi) * (HEAVY_NQ2 + LIGHT_NQ2 * w_light)


def alpha_charge_range(alpha=ALPHA_0):
    return {k: alpha_charge(w, alpha) for k, w in W_LIGHT.items()}


def xq_charge():
    """X_q = m_q / Lambda_3: 1 - d ln Lambda_3/d ln s = 1 - 2/9."""
    return 1.0 - 2.0 / 9.0


def mu_charge():
    return importlib.import_module("core.03_lanes.scalar_tensor.uet_mu_route_b").mu_charge()


def alpha_mu_ratio(w_light=1.0):
    return alpha_charge(w_light) / mu_charge()


def e3_e2_drift(dlns_dt, w_light=1.0, k=K_E3_E2):
    """d ln(nu_E3/nu_E2)/dt for a given d ln s/dt."""
    return k * alpha_charge(w_light) * dlns_dt


def dlns_dt_interval(alpha_drift, alpha_sigma, n_sigma=2.0, w_light=1.0):
    """Interval of d ln s/dt allowed by an alpha drift a +- n sigma (q_alpha > 0, so the order is kept)."""
    q = alpha_charge(w_light)
    return (alpha_drift - n_sigma * alpha_sigma) / q, (alpha_drift + n_sigma * alpha_sigma) / q


def alpha_low_numeric(s, w_light=1.0, alpha_uv=1.0 / 128.0, mu_uv=1.0e6, rtol=1e-12):
    """Second route: integrate d(1/alpha)/d ln mu = -(2/3pi) sum_{M_f < mu} N_c Q^2 downward from mu_uv,
    with thresholds M_f scaled by s (light ones by s^w_light), and return alpha below the lightest threshold."""
    from scipy.integrate import solve_ivp

    th = sorted(((m * s ** (w_light if light else 1.0), n * q) for n, q, m, light in FERMIONS), reverse=True)
    edges = [mu_uv] + [m for m, _ in th] + [0.1 * th[-1][0]]
    inv = 1.0 / alpha_uv
    for hi, lo in zip(edges[:-1], edges[1:]):
        nq2 = sum(c for m, c in th if m <= lo * (1 + 1e-12))  # fermions lighter than this segment screen it
        sol = solve_ivp(lambda t, y: [-(2.0 / (3.0 * math.pi)) * nq2], (math.log(hi), math.log(lo)), [inv],
                        method="RK45", rtol=rtol, atol=1e-14)
        inv = sol.y[0, -1]
    return 1.0 / inv


def report() -> dict:
    r = alpha_charge_range()
    q_mu = mu_charge()
    return {"q_alpha": r, "q_mu": q_mu, "q_xq": xq_charge(),
            "alpha_over_mu": {k: v / q_mu for k, v in r.items()},
            "e3_e2_per_unit_dlns": {k: K_E3_E2 * v for k, v in r.items()}}


if __name__ == "__main__":  # pragma: no cover
    print(report())
