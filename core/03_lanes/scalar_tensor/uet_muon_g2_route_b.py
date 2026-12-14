"""Wave MG1 (core, for topic 0.8): what does psi add to the muon anomalous magnetic moment in route B?

Question: topic 0.8 asks whether UET explains the muon g-2 difference. Field, 2025: Fermilab final
a_mu = 116592070.5(14.8) x 1e-11 (127 ppb, arXiv June 2025); Muon g-2 Theory Initiative White Paper 2025 eq. 9.6,
Delta a_mu = a_exp - a_SM = 38(63) x 1e-11. There is no anomaly left to explain; what UET adds can only be bounded.

Physics in words (before the numbers): in route B every mass carries s(psi) = exp(beta_s psi / M), so a uniform shift of
psi changes no ratio and a_mu (a dimensionless function of mass ratios and alpha) does not move. What remains is psi as a
virtual particle: m_mu(psi) = m_mu (1 + beta_s psi / M + ...) is a Yukawa coupling y = beta_s m_mu / M of a scalar much
lighter than the muon. The one-loop scalar contribution is of order y^2 / (8 pi^2) ~ (m_mu / M)^2 beta_s^2 / 80, about
1e-52 at the T051 bound: nothing.

[AI derivation; core/05_tests/physics/test_uet_muon_g2_route_b.py]
1. Uniform psi: a_mu depends on ratios m_mu/m_e, m_mu/m_had (all carry s in route B; Lambda_QCD carries s^(2/9), so
   m_mu / Lambda_QCD moves with s^(7/9): the hadronic part shifts by 2 (7/9) Delta ln s times a_had; with T051's
   |Delta ln s| this is bounded below; computed in summary()).
2. Virtual psi: L contains -y psi mubar mu with y = beta_s m_mu / M. Standard one-loop neutral scalar result
   (Leveille 1978; Jegerlehner & Nyffeler 2009 [recall]):
       Delta a = y^2 / (8 pi^2) int_0^1 dx (1 - x)^2 (1 + x) / ((1 - x)^2 + x r^2),  r = m_psi / m_mu,
   -> (3/2) y^2 / (8 pi^2) for r -> 0, and -> y^2 / (8 pi^2 r^2) (ln r^2 - 7/6) for r >> 1.
3. The quadratic xi_c coupling gives psi psi mubar mu ~ xi_c m_mu / M^2; in the dark-matter background psi_0 it adds an
   effective Yukawa xi_c m_mu psi_0 / M^2, smaller by psi_0 / M (about 5e-11 locally, addendum 14) than an O(1) beta_s
   would give: not computed further.
Nearest known theory: light scalar (dilaton / Higgs-portal) contributions to g-2. Not UET-distinct.
Result: y = 3.8e-25 at the T051 bound; Delta a_virtual = 2.8e-51 (light psi), against a 2-sigma room of 1.6e-9; filling it
would need beta_s ~ 7e15. A drift of psi as large as Oklo allows (|Delta ln s| 5.1e-9) moves the hadronic part by about
6e-16. UET in route B neither explains nor is bounded by the muon g-2.
What the action does not fix: beta_s (bounded by T051), m_psi.
"""

from __future__ import annotations

import math

from scipy.integrate import quad

M_REDUCED_GEV = 2.435e18
M_MU_GEV = 0.1056583755  # [recall] PDG
BETA_S_MAX = 8.8e-6      # T051 bound used in route B
DELTA_A_CENTRAL, DELTA_A_SIGMA = 38e-11, 63e-11  # WP25 eq. 9.6
A_HVP_LO = 7e-8  # [recall] order of the leading hadronic vacuum polarisation, for the uniform-shift estimate only


def loop_integral(r: float) -> float:
    return quad(lambda x: (1 - x) ** 2 * (1 + x) / ((1 - x) ** 2 + x * r * r), 0.0, 1.0,
                epsabs=0, epsrel=1e-12, limit=200)[0]


def yukawa(beta_s: float) -> float:
    return beta_s * M_MU_GEV / M_REDUCED_GEV


def delta_a_virtual(beta_s: float, m_psi_gev: float) -> float:
    y = yukawa(beta_s)
    return y * y / (8 * math.pi**2) * loop_integral(m_psi_gev / M_MU_GEV)


def delta_a_uniform(dln_s: float) -> float:
    """Shift of the hadronic part when m_mu / Lambda_QCD moves as s^(7/9): a_had ~ (m_mu / Lambda)^2."""
    return 2.0 * (7.0 / 9.0) * dln_s * A_HVP_LO


def summary() -> dict:
    return {
        "yukawa_at_T051_bound": yukawa(BETA_S_MAX),
        "delta_a_virtual(m_psi=1e-29 GeV)": delta_a_virtual(BETA_S_MAX, 1e-29),
        "two_sigma_room": DELTA_A_CENTRAL + 2 * DELTA_A_SIGMA,
        "beta_s_needed_for_2sigma_room": math.sqrt((DELTA_A_CENTRAL + 2 * DELTA_A_SIGMA)
                                                   / delta_a_virtual(1.0, 1e-29)),
        "delta_a_uniform(dln_s=5.1e-9, Oklo)": delta_a_uniform(5.1e-9),
    }


if __name__ == "__main__":
    for k, v in summary().items():
        print(k, "%.3g" % v)
