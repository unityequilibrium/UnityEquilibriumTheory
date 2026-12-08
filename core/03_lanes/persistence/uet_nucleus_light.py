"""Wave DE1 (topic 0.2): what nuclear luminosity does each way of paying the jet predict?

Question (author 2026-12-07: "What would decide it", then "คำนวณเลย"; the question is an AI choice following PB1).
PB1 sorted 20 systems into hot gas, cold gas through a disc (jet efficiency eta = 0.1), MAD jet (eta = 1.4) and spin
store, but the split depended on AI choices. The three ways need different accretion onto the hole, and accreting gas
shines: L_nuc = eps(mdot) Mdot c^2. This wave predicts L_nuc per system and asks whether the predictions are far
enough apart, given the spread of eps in the field's models, for measured nuclei to tell them apart.

Field: radiative efficiency of hot accretion flows with outflows, Xie & Yuan 2012 (1207.3113, Table 1 and eq. 11
[full text]): eps = eps0 (Mdot_net / Mdot_c)^a, Mdot_c = 1e-2 Mdot_Edd, Mdot_Edd = 10 L_Edd / c^2, alpha = 0.1, for
electron heating delta = 1e-3 to 0.5; inflow falls as R^0.5 outside ~10 R_s (Yuan, Wu & Bu 2012 [recall, quoted in
Xie & Yuan]); MS 0735.6+7421's faint nucleus was read as a sign of spin power (McNamara et al. 2009 [recall]).
Not UET-distinct. Mapping (scenario = PB1 class; Mdot at the horizon = P / (eta c^2)): AI.

Results [AI derivation; checked in core/05_tests/physics/test_nucleus_light.py]
1. eps(mdot) from Xie & Yuan's piecewise fit (pieces meet within 4%, table rounding); above the top of their table (hot flow
   ends near 5-7e-3 Mdot_Edd) the AI uses the thin-disc value 0.1 (the paper says efficiency there is comparable).
2. Disc and MAD scenarios: Mdot = P / (eta c^2), L = eps(mdot) P / eta, so L_disc / L_MAD = 14 (eps_disc / eps_MAD) >= 14
   because eps rises with mdot.
3. Spin store: the hole still swallows hot gas. Horizon rate Mdot_B (10 R_s / R_B)^0.5 from the JF1 Bondi rate (AI
   choice of the field's s = 0.5), L_spin = eps L. Predicted L_nuc for each scenario and system, at delta = 1e-3 and
   0.5: topics/0.2_Black_Hole_Physics/Result/de1_nucleus_light_2026-12-07.json (script
   core/03_lanes/persistence/de1_nucleus_light_rafferty.py).
   Over the four delta values (20 systems): disc and MAD bands never overlap in 20 of 20, but the median gap is only
   0.58 dex (mostly the factor 14 in eta); MAD and spin bands are apart in 18 of 20, median gap 4.1 dex. MS 0735.6+7421:
   L_MAD 1.2-4.9e44, L_spin 4e35-2e37 erg/s; Zw 3146: L_MAD 3e43-1.9e44, L_spin 8e37-4e39 erg/s.
4. A marginally stable (Q = 1) Keplerian disc of sound speed c_s holds M(<r) = 4 c_s sqrt(G M r) / G of gas:
   1.9e8 M_sun inside 100 pc for M = 1e9 M_sun, c_s = 10 km/s (median over the 20 holes 1.6e8); the disc route needs about this much cold gas when
   alpha is near alpha_need (LS1), a target for CO maps.

Where it fails: bolometric luminosities (an X-ray band needs a correction not modelled); alpha = 0.1 in the hot flow;
the thin-disc 0.1 above the hot-flow range is an AI choice; hole masses from sigma or K-band; P_cav a lower limit.
"""

from __future__ import annotations

from math import sqrt

C = 2.998e10
L_EDD_PER_MSUN = 1.26e38
G_KPC = 4.30091e-6  # kpc (km/s)^2 / M_sun
# Xie & Yuan 2012 Table 1 (alpha = 0.1): upper edge of each piece in Mdot_Edd units, eps0, a
XY12 = {
    0.5: [(2.9e-5, 1.58, 0.65), (3.3e-3, 0.055, 0.076), (5.3e-3, 0.17, 1.12)],
    0.1: [(9.4e-5, 0.12, 0.59), (5.0e-3, 0.026, 0.27), (6.6e-3, 0.50, 4.53)],
    1e-2: [(1.6e-5, 0.069, 0.69), (5.3e-3, 0.027, 0.54), (7.1e-3, 0.42, 4.85)],
    1e-3: [(7.6e-5, 0.065, 0.71), (4.5e-3, 0.020, 0.47), (7.1e-3, 0.26, 3.67)],
}
THIN = 0.1


def mdot_edd(m_sun: float) -> float:
    """g/s, Mdot_Edd = 10 L_Edd / c^2 (Xie & Yuan's convention)."""
    return 10.0 * L_EDD_PER_MSUN * m_sun / C**2


def efficiency(mdot_over_edd: float, delta: float) -> float:
    """Result 1."""
    x = mdot_over_edd / 1e-2
    for top, eps0, a in XY12[delta]:
        if mdot_over_edd <= top:
            return eps0 * x**a
    return THIN


def luminosity(mdot: float, m_sun: float, delta: float) -> float:
    return efficiency(mdot / mdot_edd(m_sun), delta) * mdot * C**2


def jet_scenario_luminosity(p_jet: float, eta: float, m_sun: float, delta: float) -> float:
    """Result 2."""
    return luminosity(p_jet / (eta * C**2), m_sun, delta)


def horizon_rate_from_bondi(mdot_bondi: float, r_bondi_kpc: float, m_sun: float, s: float = 0.5) -> float:
    """Result 3: Mdot_B (10 R_s / R_B)^s."""
    r_s_kpc = 2.0 * G_KPC * m_sun / (C / 1e5) ** 2
    return mdot_bondi * min(1.0, 10.0 * r_s_kpc / r_bondi_kpc) ** s


def toomre_disc_mass(c_s_kms: float, m_sun: float, r_kpc: float) -> float:
    """Result 4, M_sun."""
    return 4.0 * c_s_kms * sqrt(G_KPC * m_sun * r_kpc) / G_KPC


if __name__ == "__main__":
    print(toomre_disc_mass(10.0, 1e9, 0.1))
    for d in XY12:
        print(d, [round(efficiency(m, d), 5) for m in (1e-6, 1e-4, 1e-3, 5e-3, 1e-2)])
