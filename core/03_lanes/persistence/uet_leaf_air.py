"""Wave LA1 (layer 3 supply chain, share f2, leaf-to-ecosystem step 1): how much does a leaf warmer than the air lower the
water-use efficiency of wave PF1?

Question (author, 2026-12-11, in chat: "ต่อๆ" after the words-first note): PF1 (uet_plant_share.py) used the air's vapour
deficit D. A sunlit canopy is warmer than the air above it, so the deficit that drives water out of the leaf is larger.

Correction to the words-first note [stated plainly]: the note said the leaf-to-air temperature gap comes from Kleidon's
maximum-power solution with no new value. It does not. Kleidon's eq. 3 gives T_s - T_r, where T_r is the radiative
(emission) temperature of the atmosphere, not the air at canopy height. The maximum-power solution fixes the SENSIBLE heat
the surface must shed (H_opt = gamma/(s+gamma) J_opt when water does not limit, H = J_opt - L P when it does); how warm
the canopy gets to shed it needs one more position value, the aerodynamic conductance g_a (wind, canopy roughness).

Physics [AI derivation; field: bulk transfer and the Penman-Monteith canopy energy balance, Monteith and Unsworth,
Principles of Environmental Physics, ch. 11-13; Jarvis and McNaughton 1986 for canopy-air coupling]:
    H = rho c_p g_a (T_c - T_a)  ->  dT = H / (rho c_p g_a),
    D_c = e_sat(T_a + dT) - e_a = D_a + [e_sat(T_a + dT) - e_sat(T_a)],
and the water-use efficiency of PF1 is taken at the canopy deficit, A/E = c_a (1 - chi(D_c)) / (1.6 D_c), with the
least-cost chi also set at D_c (the leaf sees D_c). The ratio WUE(D_c)/WUE(D_a) is the step's factor.

Sign: H >= 0 under sunlight, so dT >= 0, D_c >= D_a and the factor <= 1; it is smaller (stronger) where rain limits
evaporation, because more of J_opt leaves as sensible heat. Limits: g_a -> infinity gives dT -> 0 and factor 1 (PF1);
rain not limiting and s >> gamma gives H -> 0.

What this does NOT fix: g_a (position: wind and canopy height), daytime weighting, shaded leaves and mesophyll CO2 drop
(steps 2-3 of the words-first note). Nearest known theory: Penman-Monteith with canopy decoupling. Not UET-distinct.
"""

from __future__ import annotations

from math import exp

import importlib

ps = importlib.import_module("core.03_lanes.persistence.uet_plant_share")

RHO_CP = 1200.0  # J m^-3 K^-1, air near the surface [recall]


def e_sat(T: float) -> float:
    """Saturation vapour pressure, Pa (Magnus form, same as PF1's slope)."""
    return 611.2 * exp(17.62 * T / (243.12 + T))


def sensible_heat(R_s: float, R_t0: float, T: float, P_w: float) -> float:
    """H = J_opt - L E with L E from PF1 (equilibrium partition, capped by rain), W/m2."""
    return ps.j_opt(R_s, R_t0) - ps.evaporation(R_s, R_t0, T, P_w)


def canopy_warming(H: float, g_a: float) -> float:
    """T_c - T_a = H / (rho c_p g_a), K."""
    return H / (RHO_CP * g_a)


def canopy_deficit(T_a: float, D_a: float, dT: float) -> float:
    return D_a + e_sat(T_a + dT) - e_sat(T_a)


def wue_factor(R_s: float, R_t0: float, T_a: float, P_w: float, D_a: float, ca: float, g_a: float, **kw) -> float:
    """WUE at the canopy deficit over WUE at the air deficit."""
    dT = canopy_warming(sensible_heat(R_s, R_t0, T_a, P_w), g_a)
    D_c = canopy_deficit(T_a, D_a, dT)
    return ps.wue_molar(T_a, D_c, ca, **kw) / ps.wue_molar(T_a, D_a, ca, **kw)


def report() -> dict:
    """AI example climates as in PF1 (not data); g_a over a typical range 0.01-0.05 m/s [recall]."""
    ca = 40.0
    out = {}
    cases = {"humid": (200.0, 60.0, 25.0, 1e9, 1500.0), "dry": (250.0, 80.0, 25.0, 20.0, 2500.0)}
    for name, (Rs, Rt0, T, Pw, D) in cases.items():
        H = sensible_heat(Rs, Rt0, T, Pw)
        out[f"H_{name}"] = H
        for ga in (0.01, 0.02, 0.05):
            dT = canopy_warming(H, ga)
            out[f"dT_{name}_ga{ga}"] = dT
            out[f"factor_{name}_ga{ga}"] = wue_factor(Rs, Rt0, T, Pw, D, ca, ga)
    out["eta_water_humid_ga0.02"] = ps.eta_water(25.0, 1500.0, ca) * out["factor_humid_ga0.02"]
    out["eta_water_dry_ga0.02"] = ps.eta_water(25.0, 2500.0, ca) * out["factor_dry_ga0.02"]
    return out


if __name__ == "__main__":
    for k, v in report().items():
        print(f"{k}: {v:.4g}")
