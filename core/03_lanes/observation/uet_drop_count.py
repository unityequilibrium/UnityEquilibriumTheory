"""Wave DC1 (topics 0.12 and 0.26): do the vacuum drops at the electroweak and QCD transitions shift the 4 pi count?

Question (author, chat 2026-12-09: Lambda is set after the last vacuum drop, then "คำนวณเลย"): wave VD1 showed that
a vacuum drop at a phase transition is a difference and curves space. The 4 pi seed (wave SC1, Padmanabhan's
CosMIn count) ties Lambda to the inflation scale through the history in between. Does the extra vacuum energy
before the drops change that count, and so the Lambda the seed gives, and by how much?

Established models used:
- Padmanabhan & Padmanabhan 2013 (1302.3226) and Padmanabhan 2016 (1603.08658, eqs. 57-62), read in passages for
  SC1: I_c = (2/3 pi) ln(r_max / r_end), I_c = 4 pi; rho_L = (4/27) rho_in^(3/2) rho_eq^(-1/2) exp(-36 pi^2).
- Bag-model equation of state for a vacuum term B in a plasma: rho = a T^4 + B, p = a T^4 / 3 - B (standard;
  e.g. Kolb & Turner, The Early Universe [recall]).
- Lattice results that the Standard-Model QCD and electroweak transitions are crossovers, i.e. adiabatic
  (Aoki et al. 2006, Nature 443, 675; Kajantie et al. 1996, PRL 77, 2887 [recall]).
- Entropy dilution after a strongly supercooled transition: the vacuum energy turns into radiation at T_n,
  Delta = ((rho_r(T_n) + dV) / rho_r(T_n))^(3/4) (standard estimate [recall]).

[AI derivation; checked in core/05_tests/physics/test_drop_count.py]
1. The count depends only on its two ends, r_end = 1/(a_end H_inf) and r_max (the turn to acceleration), as
   long as the comoving Hubble radius grows monotonically in between (decelerating history).
2. In a plasma with a vacuum term B, energy conservation d rho = -3 (rho + p) da / a gives 4 a T^3 dT =
   -4 a T^4 da / a: B cancels, T ~ 1/a. A vacuum drop in equilibrium changes how fast time runs (H), not how
   the scale factor maps to temperature. With entropy conserved through the transition (crossover, or a
   quasi-static mixed phase), a_end is unchanged and the count, and the Lambda it gives, shift by exactly zero.
3. Only entropy made at the transition moves the count. With comoving entropy raised by Delta after inflation,
   a_end falls by Delta^(-1/3), and solving ln(a_end H_inf r_max) = 6 pi^2 in matter + Lambda gives
       rho_L = [rho_r0^(1/4) rho_inf^(1/4) G Delta^(-1/3) 2^(1/3) rho_m0^(-1/3) / (sqrt3 exp(6 pi^2))]^6,
   i.e. rho_L ~ Delta^-2 at a fixed inflation scale (or V^(1/4) ~ Delta^(1/3), r ~ Delta^(4/3) at fixed rho_L).
   At Delta = 1, G = 1 this is Padmanabhan's eq. 59 exactly.
4. A vacuum larger than the radiation before conversion (dV > rho_r(T_n)) accelerates: the Hubble radius falls
   again and step 1 no longer holds. That boundary is T_n < (dV / a)^(1/4).

Results (report(); AI-recalled inputs: g = 61.75 above the QCD transition, 106.75 above the electroweak one,
B^(1/4) = 145-235 MeV, dV_EW = m_H^2 v^2 / 8 = 1.19e8 GeV^4):
- Standard Model (both crossovers): Delta = 1, shift of the 4 pi Lambda exactly zero. The author's
  "set after the last drop" and the 4 pi seed are compatible with no tuning.
- A hypothetical first-order QCD transition converting at T_n = 150 MeV: Delta = 1.03-1.22, Lambda x 0.94-0.68;
  at T_n = 100 MeV: Delta = 1.16-1.99, Lambda x 0.74-0.25; acceleration sets in below T_n = 68-111 MeV.
- Electroweak first-order at T_n = 160 GeV: Delta = 1.004, Lambda x 0.992; at 50 GeV: Delta = 1.38, x 0.52;
  acceleration below about 43 GeV.

What this does NOT fix: why the seed is 4 pi; the inflation scale itself; transitions outside the Standard
Model (a dark sector could add entropy). Not UET-distinct: Padmanabhan's count with standard thermal history.
"""

from __future__ import annotations

import importlib
import math

sc1 = importlib.import_module("core.03_lanes.observation.uet_seed_count_inflation")

G_QCD = 61.75
G_EW = 106.75
BAG_QUARTER = (0.145, 0.235)     # GeV [recall]
DV_EW = 125.25 ** 2 * 246.22 ** 2 / 8.0  # GeV^4, tree-level Higgs depth


def rad_density(t: float, g: float) -> float:
    """rho_r = (pi^2 / 30) g T^4 (GeV^4)."""
    return math.pi ** 2 / 30.0 * g * t ** 4


def dlnT_dlna(t, a_coef, bag):
    """d ln T / d ln a for rho = a T^4 + B, p = a T^4 / 3 - B (B constant in the phase)."""
    rho = a_coef * t ** 4 + bag
    p = a_coef * t ** 4 / 3 - bag
    drho_dT = 4 * a_coef * t ** 3
    return -3 * (rho + p) / (drho_dT * t)


def dilution(dv: float, t_n: float, g: float) -> float:
    """Entropy factor when a vacuum dV turns into radiation at T_n."""
    r = rad_density(t_n, g)
    return ((r + dv) / r) ** 0.75


def accel_temperature(dv: float, g: float) -> float:
    """Below this T_n the false vacuum outweighs radiation and the universe accelerates before conversion."""
    return (dv / (math.pi ** 2 / 30.0 * g)) ** 0.25


def rho_lambda_from_count(v4: float, rho_m0: float, rho_r0: float, gfac: float = 1.0, delta: float = 1.0,
                          mu: float = 1.0) -> float:
    """rho_L solving ln(a_end H_inf r_max) = 6 pi^2 mu with matter + Lambda at the turn (GeV^4, M_P cancels)."""
    base = (rho_r0 ** 0.25 * v4 * gfac * delta ** (-1.0 / 3.0) * 2.0 ** (1.0 / 3.0) * rho_m0 ** (-1.0 / 3.0)
            / (math.sqrt(3.0) * math.exp(6.0 * math.pi ** 2 * mu)))
    return base ** 6


def lambda_factor(delta: float) -> float:
    return delta ** -2.0


def report() -> dict:
    out = {"qcd": [], "ew": []}
    for t_n in (0.150, 0.100):
        for b in BAG_QUARTER:
            d = dilution(b ** 4, t_n, G_QCD)
            out["qcd"].append({"T_n": t_n, "B14": b, "Delta": d, "Lambda_factor": lambda_factor(d)})
    out["qcd_accel_T"] = [accel_temperature(b ** 4, G_QCD) for b in BAG_QUARTER]
    for t_n in (160.0, 50.0):
        d = dilution(DV_EW, t_n, G_EW)
        out["ew"].append({"T_n": t_n, "Delta": d, "Lambda_factor": lambda_factor(d)})
    out["ew_accel_T"] = accel_temperature(DV_EW, G_EW)
    return out


if __name__ == "__main__":  # pragma: no cover
    import json
    print(json.dumps(report(), indent=1))
