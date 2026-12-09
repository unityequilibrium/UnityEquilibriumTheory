"""Wave SR1 (topics 0.26 and 0.12): which rule for counting slots on the seed sphere do the data still allow?

Question (author, chat 2026-12-09: "Why 4π", then "คำนวณเลย"): 4 pi = area of one Planck sphere (4 pi L_P^2) with
one slot per Planck area. The author already chose the seed size (one Planck sphere, 2026-12-04); the open part is
the number of slots per Planck area, mu (I_c = 4 pi mu). Because mu sits in an exponent (ln V^1/4 rises by
6 pi^2 = 59.2 per unit mu), data on the inflation scale bound mu. Which counting rules of the field survive?

Established models used:
- Padmanabhan's count (1302.3226; 1603.08658 eqs. 57-62; wave SC1 `uet_seed_count_inflation.py`):
  ln V^1/4 = 6 pi^2 mu - ln R_max - ln(rho_r0^1/4 G x^e / (sqrt3 M_P H0)), e = 1/(3(1+w)) - 1/4,
  reheating with constant w until rho_rh = x V, then radiation.
- Upper bound: tensor-to-scalar ratio r < 0.036 (BICEP/Keck 2021 [recall]), r = V / (1.5 pi^2 A_s M_P^4)
  (single-field slow roll, V at CMB exit = rho_inf, as in SC1).
- Lower bound: reheating temperature above 5 MeV for nucleosynthesis and neutrino decoupling (Hasegawa et al.
  2019 give about 4-5 MeV [recall]); rho_rh >= (pi^2/30) 10.75 T^4. 1 MeV is also reported as a loose case.
- Reheating equation of state 0 <= w <= 1 (w <= 1 by causality; w = 1 is kination).
- Candidate rules [recall; mapping to mu is an AI choice]: Padmanabhan's one slot per Planck area (mu = 1);
  Bekenstein-Hawking entropy A / 4 (mu = 1/4); bits S / ln 2 = A / (4 ln 2) (mu = 0.361); loop quantum gravity
  punctures each carrying the smallest area 4 sqrt3 pi gamma L_P^2 (mu = 1 / (4 sqrt3 pi gamma); gamma = 0.2375
  Meissner 2004, 0.274 Ghosh-Mitra [recall]: mu = 0.193, 0.168).

[AI derivation; checked in core/05_tests/physics/test_seed_rule_bounds.py]
With u = ln x <= 0 and L1(mu) = ln V^1/4 at instant reheating (x = 1):
  r bound:   L1 - e u <= L_b = ln V_b^1/4;   BBN bound: u (1 - 4e) + 4 L1 >= ln rho_BBN.
Since 1 - 4e >= 2/3 > 0 for every w in [0, 1], the BBN bound is easiest at u = 0: L1 >= ln rho_BBN / 4 for all w.
For w <= 1/3 (e >= 0) the r bound is easiest at u = 0: L1 <= L_b. For w > 1/3 (e < 0) a long stiff phase lowers V;
the widest case w = 1 gives L1 <= (4/3)(L_b - ln rho_BBN / 16).

Results (report(); Planck 2018 inputs of SC1, Standard-Model g correction):
- Allowed mu: 0.326 to 1.038 for reheating with w <= 1/3; up to 1.276 with a kination phase (w = 1).
  With the loose 1 MeV floor the lower end is 0.299.
- Padmanabhan's mu = 1 is allowed (V^1/4 = 1.46e15 GeV, r = 4.2e-6): it sits 0.04 below the upper edge.
- Bekenstein-Hawking A/4 (mu = 1/4) is excluded: it needs V^1/4 = 7.5e-5 GeV, far below the 5 MeV reheating floor.
- Bits (mu = 0.361) is allowed, near the lower edge (V^1/4 = 0.053 GeV).
- Loop-quantum-gravity punctures (mu = 0.19, 0.17) are excluded.
So the data keep "one slot per Planck area" and "one bit per Planck-area entropy" and drop the A/4 count and the
punctures. Why mu is 1 (or 0.36) is still not derived.

What this does NOT fix: the reason for the slot size; inflation models with V at CMB exit far from rho_inf; a
reheating history with changing w. Not UET-distinct: Padmanabhan's count with standard bounds.
"""

from __future__ import annotations

import importlib
import math

import numpy as np

sc1 = importlib.import_module("core.03_lanes.observation.uet_seed_count_inflation")

R_BOUND = 0.036
T_BBN = 5.0e-3     # GeV
T_BBN_LOOSE = 1.0e-3
G_BBN = 10.75
GAMMA_LQG = (0.2375, 0.274)

CANDIDATES = {
    "Padmanabhan, one slot per Planck area": 1.0,
    "Bekenstein-Hawking A/4": 0.25,
    "bits A/(4 ln 2)": 1.0 / (4.0 * math.log(2.0)),
    "LQG punctures, gamma 0.2375": 1.0 / (4.0 * math.sqrt(3.0) * math.pi * GAMMA_LQG[0]),
    "LQG punctures, gamma 0.274": 1.0 / (4.0 * math.sqrt(3.0) * math.pi * GAMMA_LQG[1]),
}


def _rmax() -> float:
    return sc1.rmax_numeric(sc1.OMEGA_M, sc1.OMEGA_R)


def ln_v(mu: float, x: float = 1.0, w: float = 1.0 / 3.0) -> float:
    """ln V^1/4 (GeV) from the 4 pi mu count with reheating (x, w), Standard-Model g factor."""
    return math.log(sc1.inflation_scale(_rmax(), mu=mu, gfac=sc1.g_factor(), x=x, w=w))


def ln_v_bound(r_bound: float = R_BOUND) -> float:
    return 0.25 * math.log(r_bound * 1.5 * math.pi ** 2 * sc1.A_S * sc1.M_P ** 4)


def ln_rho_bbn(t: float = T_BBN) -> float:
    return math.log(math.pi ** 2 / 30.0 * G_BBN * t ** 4)


def mu_of_l1(l1: float) -> float:
    """Invert L1(mu) = ln V^1/4 at x = 1 (linear in mu with slope 6 pi^2)."""
    l_at_1 = ln_v(1.0)
    return 1.0 + (l1 - l_at_1) / (6.0 * math.pi ** 2)


def mu_range(t_bbn: float = T_BBN, stiff: bool = False) -> tuple[float, float]:
    lb, lr = ln_v_bound(), ln_rho_bbn(t_bbn)
    lo = mu_of_l1(lr / 4.0)
    hi = mu_of_l1((4.0 / 3.0) * (lb - lr / 16.0)) if stiff else mu_of_l1(lb)
    return lo, hi


def allowed_by_scan(mu: float, t_bbn: float = T_BBN, ws=None, us=None) -> bool:
    """Second route: is there a reheating (w, x) meeting both bounds?"""
    ws = np.linspace(0.0, 1.0, 41) if ws is None else ws
    us = np.linspace(-400.0, 0.0, 8001) if us is None else us
    lb, lr = ln_v_bound(), ln_rho_bbn(t_bbn)
    l1 = ln_v(mu)
    for w in ws:
        e = 1.0 / (3.0 * (1.0 + w)) - 0.25
        lv = l1 - e * us
        ok = (lv <= lb) & (us + 4.0 * lv >= lr)
        if np.any(ok):
            return True
    return False


def report() -> dict:
    out = {"mu_range_w_le_third": mu_range(), "mu_range_kination": mu_range(stiff=True),
           "mu_range_loose_1MeV": mu_range(T_BBN_LOOSE), "candidates": {}}
    lo, hi = mu_range(stiff=True)
    for name, mu in CANDIDATES.items():
        v4 = math.exp(ln_v(mu))
        out["candidates"][name] = {"mu": mu, "V14_GeV_instant": v4, "r_instant": sc1.tensor_ratio(v4),
                                   "allowed": lo <= mu <= hi}
    return out


if __name__ == "__main__":  # pragma: no cover
    import json
    print(json.dumps(report(), indent=1))
