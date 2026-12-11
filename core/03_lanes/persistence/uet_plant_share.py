"""Wave PF1 (layer 3 supply chain, share f2): how much absorbed sunlight land plants keep, from position and selection.

Question (author, 2026-12-11, in chat: research f2 by both paths together; "Yes, join them"): the supply chain of wave SC2
(uet_supply_chain.py) needs the share f2 * eta2 that plants keep of the light they absorb. Field map:
topics/0.22_Biophysics_Origin_of_Life/Doc/LITERATURE_MAP_PLANT_LIGHT_SHARE_2026-12-11.md.

Two field results, joined here.
- Path A (position; Kleidon 2021, BBA Bioenergetics 1862:148303, arXiv 2005.06529, eqs. 4, 6, 7, 8, 9, read in full text):
  the surface-to-air exchange is a heat engine at maximum power. With the surface energy balance linearised,
  the power G = J (T_s - T_r)/T_r peaks at J_opt = (R_s - R_t0)/2; when water does not limit, the latent part is
  L E = s/(s + gamma) J_opt, and when it does, E = P. Kleidon then turns E into photosynthesis with a water-use
  efficiency FITTED to the same data (eta_water = Delta H_c A / (L E) = 0.034, i.e. 2.2 gC per kg water).
- Path B (selection; P-model, Stocker et al. 2020 GMD 13:1545, eqs. 4, 8, 9 and appendix B, read in full text, from
  Prentice et al. 2014 and Wang et al. 2017): plants that persist set the leaf-internal CO2 share chi = c_i/c_a where
  the summed unit costs of water transport and carboxylation per carbon gained are least,
      chi = G*/c_a + (1 - G*/c_a) xi / (xi + sqrt(D)),   xi = sqrt(beta (K + G*) / (1.6 eta*)),
  with Fick's law A = g_s c_a (1 - chi) and E = 1.6 g_s D (all pressures in Pa), so the water-use efficiency is
      A / E = c_a (1 - chi) / (1.6 D)   [mol C per mol water].
  beta = 146 is the field's cost ratio (Stocker 2020 refit on FLUXNET GPP; Wang 2017 gave 240 from leaf delta-13C).

Join [AI derivation]: replace Kleidon's fitted efficiency by path B's,
    eta_water = (Delta H_c M_C / (L M_W)) * c_a (1 - chi) / (1.6 D),
    eta_light = eta_water * L E / R_s,  E = min( s/(s+gamma) (R_s - R_t0) / (2 L), P ),
so the share plants keep comes from light, rain, air dryness, temperature and CO2 only. In the UET supply chain this is
f2 * eta2: path A is the layer-2 maximum-power rule (same family as D13, uet_openness_layer3.py), path B is layer-3
selection (the persisting structure is the cheapest per unit gained, as R* is in T007).

Size at the module's AI example climates: see report(). The joined eta_water is 0.04-0.06 for daytime D = 1-2 kPa
against Kleidon's fitted 0.034; the gap is the leaf-to-ecosystem step (night respiration excluded from GPP, soil
evaporation inside E, daytime versus mean D), which this wave does not compute.

What this does NOT fix: R_s, R_t0, P, D, T, c_a (position and history); beta is the field's fitted cost ratio, not
derived from the action. Transpiration is taken as all of E (upper bound; Kleidon's data give about 88%).
Nearest known theory: Kleidon's maximum-power land surface plus the P-model's least-cost optimality. Not UET-distinct;
the gain, if it holds against data, is removing the fitted water-use efficiency from Kleidon's estimate.
"""

from __future__ import annotations

from math import exp, sqrt

# Constants [field values as cited above; Magnus coefficients recall]
DH_C = 39.0e3        # J per gC (Kleidon 2021, from glucose combustion)
M_C = 12.0           # g per mol C
L_V = 2.5e6          # J per kg water (Kleidon 2021)
M_W = 0.018          # kg per mol water
GAMMA_PSY = 65.0     # Pa/K psychrometric constant (Kleidon 2021)
BETA = 146.0         # P-model unit cost ratio (Stocker 2020); 240 in Wang 2017
KC25, KO25 = 39.97, 27480.0      # Pa (Bernacchi 2001 via Stocker 2020 appendix B)
DH_KC, DH_KO = 79430.0, 36380.0  # J/mol
GSTAR25 = 4.332      # Pa at 25 C, standard pressure (Stocker 2020)
DH_GSTAR = 37830.0   # J/mol (Bernacchi 2001 via Stocker 2020 appendix B)
R_GAS = 8.314
O2_FRAC = 0.209476   # mole fraction of O2 [recall]
P0 = 101325.0


def arrhenius(TK: float, dH: float) -> float:
    return exp(dH * (TK - 298.15) / (298.15 * R_GAS * TK))


def k_michaelis(T: float, p: float = P0) -> float:
    """Effective Michaelis-Menten coefficient K = Kc (1 + pO2/Ko), Pa."""
    TK = T + 273.15
    return KC25 * arrhenius(TK, DH_KC) * (1.0 + O2_FRAC * p / (KO25 * arrhenius(TK, DH_KO)))


def gamma_star(T: float, p: float = P0) -> float:
    return GSTAR25 * (p / P0) * arrhenius(T + 273.15, DH_GSTAR)


def xi(T: float, p: float = P0, beta: float = BETA, eta_rel: float = 1.0) -> float:
    return sqrt(beta * (k_michaelis(T, p) + gamma_star(T, p)) / (1.6 * eta_rel))


def chi_opt(T: float, D: float, ca: float, p: float = P0, beta: float = BETA, eta_rel: float = 1.0) -> float:
    """Least-cost c_i/c_a (P-model eq. 8)."""
    g = gamma_star(T, p) / ca
    x = xi(T, p, beta, eta_rel)
    return g + (1.0 - g) * x / (x + sqrt(D))


def wue_molar(T: float, D: float, ca: float, **kw) -> float:
    """A/E in mol C per mol water, Fick's law with the least-cost chi."""
    return ca * (1.0 - chi_opt(T, D, ca, **kw)) / (1.6 * D)


def eta_water(T: float, D: float, ca: float, **kw) -> float:
    """Kleidon's eta_water = Delta H_c A / (L E) from path B."""
    return DH_C * M_C / (L_V * M_W) * wue_molar(T, D, ca, **kw)


def sat_slope(T: float) -> float:
    """s = d e_sat / dT, Pa/K (Magnus form)."""
    es = 611.2 * exp(17.62 * T / (243.12 + T))
    return es * 17.62 * 243.12 / (243.12 + T) ** 2


def j_opt(R_s: float, R_t0: float) -> float:
    """Maximum-power turbulent heat flux (Kleidon eq. 4), W/m2."""
    return 0.5 * (R_s - R_t0)


def evaporation(R_s: float, R_t0: float, T: float, P_w: float) -> float:
    """Latent heat flux L E in W/m2: equilibrium partition of J_opt, capped by rain P_w (given in W/m2 as L P)."""
    le_pot = sat_slope(T) / (sat_slope(T) + GAMMA_PSY) * j_opt(R_s, R_t0)
    return min(le_pot, P_w)


def eta_light(R_s: float, R_t0: float, T: float, P_w: float, D: float, ca: float, **kw) -> float:
    """Share of absorbed sunlight kept as carbohydrate: f2 * eta2 of the supply chain."""
    return eta_water(T, D, ca, **kw) * evaporation(R_s, R_t0, T, P_w) / R_s


def report() -> dict:
    """AI example climates (not data): humid (rain above demand) and dry (rain below demand), 400 ppm."""
    ca = 40.0
    out = {}
    for D in (1000.0, 2000.0):
        out[f"eta_water_25C_D{int(D)}"] = eta_water(25.0, D, ca)
        out[f"chi_25C_D{int(D)}"] = chi_opt(25.0, D, ca)
    out["eta_water_kleidon_fit"] = 0.034
    out["eta_light_humid"] = eta_light(200.0, 60.0, 25.0, 1e9, 1500.0, ca)
    out["eta_light_dry"] = eta_light(250.0, 80.0, 25.0, 20.0, 2500.0, ca)
    out["eta_water_beta240_D1500"] = eta_water(25.0, 1500.0, ca, beta=240.0)
    return out


if __name__ == "__main__":
    for k, v in report().items():
        print(f"{k}: {v:.5g}")
