"""Wave SI1 (core, for topic 0.15): how strongly does dark-matter psi scatter off itself, and does it pass the cluster
collision bounds?

Question: in route (A) (an AI working choice, not the author's) psi is the dark matter. The Bullet Cluster and other
mergers bound the self-interaction of dark matter: sigma/m < 1.25 cm^2/g (68%, Bullet Cluster), < 0.47 cm^2/g (95%,
Harvey et al. 2015, 72 mergers), relaxed to <~ 2 cm^2/g by a re-analysis ("The Mismeasure of Mergers"); all read from
abstracts. What does the parent action give for psi?

Physics in words (before the numbers): the action gives psi only a mass term, m^2 psi^2 / 2, and the curvature coupling
F = 1 + xi_c psi^2 / M^2. Matter sees the Jordan metric, so in the Einstein frame (where gravity is standard) the
potential is V_E = m^2 psi^2 / (2 F^2), and expanding F^-2 gives a quartic -xi_c m^2 psi^4 / M^2. That coupling is
suppressed by (m / M)^2 ~ 1e-95 at m ~ 1e-20 eV, so the scattering should be absurdly small; the only collective
effect worth checking is the classical one (the self-interaction energy against the mass energy in a halo).

[AI derivation; core/05_tests/physics/test_uet_psi_self_interaction.py]
1. V_E = m^2 psi^2 / (2 F^2) (uet_xi_sign, Einstein-frame potential with Lambda = 0) = m^2 psi^2 / 2 - xi_c m^2 psi^4 / M^2
   + O(psi^6). Written as lambda psi^4 / 4!: lambda = -24 xi_c m^2 / M^2. The Einstein-frame kinetic term also gets
   O(xi_c psi^2 / M^2) corrections; their 2 -> 2 amplitude at threshold is of the same order, xi_c m^2 / M^2 (order of
   magnitude, AI; not computed term by term).
2. Tree-level psi psi -> psi psi for identical scalars at threshold: sigma = lambda^2 / (128 pi m^2) (amplitude -lambda,
   s = 4 m^2, factor 1/2 for identical final particles); checked by an angular integral.
3. Classical measure (psi is a classical wave at these masses): ratio of quartic to mass energy
   r = |lambda| psi^2 / (12 m^2) = 2 |xi_c| psi^2 / M^2 with psi^2 = 2 rho / m^2.
4. Wave length at the Bullet subcluster speed (4500 km/s, Markevitch et al. 2004): lambda_dB = 2 pi hbar / (m v).
Nearest known theory: fuzzy / wave dark matter (Hu, Barkana & Gruzinov 2000; Hui et al. 2017 [recall]), for which the
field already treats cluster mergers as collisionless. Not UET-distinct.
Result (|xi_c| = 3, the edge of the BBN and neutron-star window): sigma/m = 1.6e-105 cm^2/g at 2e-20 eV and 8e-104 at
1e-18 eV, about 105 orders below the merger bounds; the quartic energy is <= 3.9e-18 of the mass energy at 100 GeV/cm^3;
lambda_dB = 0.13 pc (2e-20 eV) at 4500 km/s, far below the kpc scales of the lensing maps. In route A psi is
collisionless in cluster collisions; the Bullet Cluster offset is reproduced as in cold or wave dark matter.
What the action does not fix: m and xi_c (route A is an AI working choice).
"""

from __future__ import annotations

import math

HBARC_EV_CM = 1.97327e-5  # [recall] hbar c in eV cm
M_REDUCED_EV = 2.435e27   # reduced Planck mass, eV
GRAM_EV = 5.60959e32      # [recall] 1 g c^2 in eV
KPC_CM = 3.0857e21        # [recall]
C_KM_S = 299792.458


def quartic_coupling(m_ev: float, xi_c: float) -> float:
    """lambda in lambda psi^4 / 4! from V_E = m^2 psi^2 / (2 F^2), F = 1 + xi_c psi^2 / M^2."""
    return -24.0 * xi_c * m_ev**2 / M_REDUCED_EV**2


def cross_section_ev(m_ev: float, xi_c: float) -> float:
    """sigma (eV^-2) for psi psi -> psi psi at threshold, identical scalars."""
    lam = quartic_coupling(m_ev, xi_c)
    return lam**2 / (128.0 * math.pi * m_ev**2)


def sigma_over_m_cm2_per_g(m_ev: float, xi_c: float) -> float:
    s_cm2 = cross_section_ev(m_ev, xi_c) * HBARC_EV_CM**2
    return s_cm2 / (m_ev / GRAM_EV)


def energy_ratio(rho_gev_cm3: float, m_ev: float, xi_c: float) -> float:
    """Quartic over mass energy for a classical psi of density rho: 2 |xi_c| psi^2 / M^2, psi^2 = 2 rho / m^2."""
    rho_ev4 = rho_gev_cm3 * 1e9 * HBARC_EV_CM**3
    psi2 = 2.0 * rho_ev4 / m_ev**2
    return abs(quartic_coupling(m_ev, xi_c)) * psi2 / (12.0 * m_ev**2)


def de_broglie_kpc(m_ev: float, v_km_s: float = 4500.0) -> float:
    lam_cm = 2.0 * math.pi * HBARC_EV_CM / (m_ev * v_km_s / C_KM_S)
    return lam_cm / KPC_CM


def summary() -> dict:
    out = {}
    for m in (2e-20, 1e-19, 1e-18):
        out[f"sigma_over_m(m={m:g}, |xi_c|=3) cm2/g"] = sigma_over_m_cm2_per_g(m, 3.0)
        out[f"energy_ratio(m={m:g}, rho=100 GeV/cm3, |xi_c|=3)"] = energy_ratio(100.0, m, 3.0)
        out[f"lambda_dB(m={m:g}, 4500 km/s) kpc"] = de_broglie_kpc(m)
    return out


if __name__ == "__main__":
    for k, v in summary().items():
        print(k, "%.3g" % v)
