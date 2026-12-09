"""Wave CM1 (topic 0.26): does the 2017 CosmIn model get both Lambda and the perturbation amplitude from one number?

Question (owner, chat 2026-12-09: "Check 2017 version", after the field map
topics/0.26_Cosmic_Dynamic_Frame/Doc/LITERATURE_MAP_HORIZON_SLOTS_2026-12-09.md).
Field model: T. Padmanabhan & H. Padmanabhan 2017, arXiv:1703.06144 [full text], CQG/IJMPD:
- No inflaton. The universe leaves a pre-geometric phase at radiation density rho_QG with (8 pi/3) rho_QG = E_QG^4,
  E_QG = E_Pl / nu (Planck units G = hbar = c = 1, L_P = sqrt(G hbar / c^3)).
- Cosmic information I_c = modes entering the Hubble radius from a_QG to a_Lambda (where the comoving Hubble radius
  h = 1/(aH) is largest) = (2 / 3 pi) ln(h(a_Lambda) / h(a_QG)); set I_c = 4 pi (Planck 2-sphere in Planck units).
- Their eq. (3)-(4): rho_Lambda = (4/27)(3/8 pi)^(3/2) nu^-6 rho_eq^-1/2 exp(-9 pi I_c).
- Perturbations (conservative route, their eq. 6): A = [k^3 P / 2 pi^2]^(1/2) = (c1 / nu) sqrt(4/3pi)
  [3 w^(1/2)(6w+5) / (4(3w+5)^2)]^(1/2) = 0.19 c1 / nu at w = 1/3, c1 "of order unity". The spectrum is scale
  invariant (Harrison-Zeldovich, n_s = 1), as the paper states.

[AI derivation and checks; core/05_tests/physics/test_cosmin_2017.py]
1. Closed form of I_c: with radiation only at a_QG and matter + Lambda at a_Lambda (rho_m = 2 rho_Lambda there),
   h(a_Lambda)/h(a_QG) = E_QG / (k1 (rho_Lambda^2 rho_eq)^(1/12)), k1 = 3^(1/2) 2^(-1/3) (8 pi/3)^(1/4) = 2.339,
   with rho_eq the density of each component at equality. Reproduced symbolically; checked against a direct
   numerical maximum of h(a) for the full radiation + matter + Lambda H(a).
2. Published inputs (AI choice, [recall]): Planck 2018 H0 = 67.4 km/s/Mpc, Omega_Lambda = 0.685, Omega_m = 0.315,
   z_eq = 3402, ln(1e10 A_s) = 3.044. Then rho_Lambda = 1.134e-123 and rho_eq = 2.05e-113 (Planck units).
3. With I_c = 4 pi: nu = 6.23e3 (paper: 6.2 +- 0.3 e3; reproduced). A = sqrt(A_s) = 4.58e-5 needs c1 = 1.51
   (paper: 1.54 with their A = 4.69e-5).
4. Equivalent reading: with c1 = 1 the amplitude gives nu = 4.13e3 and then rho_Lambda comes out 1.51^6 = 11.9 times the
   measured value (1.1 dex, out of a 10^120 problem). Letting c1 run over 0.5-2 moves rho_Lambda over 3.6 dex.
   So the "one nu for both" agreement holds at the level "c1 is of order one", not better.
5. Tilt: the 2017 spectrum is scale invariant, n_s = 1. Measured n_s is 0.9649 +- 0.0042 (Planck 2018 X, registered
   PLANCK2018_X_ABSTRACT) and 0.9709 +- 0.0038 (ACT DR6 P-ACT, ACT_DR6_LCDM_MAIN_TABLE): n_s = 1 sits 8.4 and
   7.7 sigma away. The 2017 perturbation route as written is excluded by the tilt; the paper's footnote 16 allows an
   inflationary phase before a_QG, which brings back the T048 picture. Reported, not a Test Card (field model).

What this does NOT fix: c1 (needs the full quantum calculation), the reason for I_c = 4 pi, a tilt. Not UET-distinct.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.optimize import minimize_scalar

MPC_M = 3.0856775814913673e22
T_PLANCK_S = 5.391247e-44
K1 = math.sqrt(3.0) * 2 ** (-1 / 3) * (8 * math.pi / 3) ** 0.25
PREF = 4 / 27 * (3 / (8 * math.pi)) ** 1.5
PLANCK18 = {"h0_kms_mpc": 67.4, "omega_l": 0.685, "omega_m": 0.315, "z_eq": 3402.0, "ln1e10as": 3.044}
NS_DATA = {"planck2018_x": (0.9649, 0.0042), "act_dr6_p_act": (0.9709, 0.0038)}


def densities(p: dict = PLANCK18) -> tuple[float, float]:
    """rho_Lambda and rho_eq (each component at equality) in Planck units."""
    h0 = p["h0_kms_mpc"] * 1e3 / MPC_M * T_PLANCK_S
    rho_c = 3 * h0 ** 2 / (8 * math.pi)
    return p["omega_l"] * rho_c, p["omega_m"] * rho_c * (1 + p["z_eq"]) ** 3


def ic_closed(rho_l: float, rho_eq: float, nu: float) -> float:
    return (2 / (3 * math.pi)) * (-math.log(nu) - math.log(K1) - (2 * math.log(rho_l) + math.log(rho_eq)) / 12)


def rho_lambda(nu: float, rho_eq: float, ic: float = 4 * math.pi) -> float:
    return PREF * nu ** -6 * rho_eq ** -0.5 * math.exp(-9 * math.pi * ic)


def nu_from_lambda(rho_l: float, rho_eq: float, ic: float = 4 * math.pi) -> float:
    return (PREF * math.exp(-9 * math.pi * ic) / (rho_l * math.sqrt(rho_eq))) ** (1 / 6)


def ic_numeric(rho_l: float, rho_eq: float, nu: float) -> float:
    """(2/3 pi) ln(h_max / h(a_QG)) for H^2 = (8 pi/3)(rho_r + rho_m + rho_Lambda), a_eq = 1 normalisation."""
    e = 1 / nu
    rho_qg = 3 * e ** 4 / (8 * math.pi)
    rad = lambda a: rho_eq * a ** -4
    mat = lambda a: rho_eq * a ** -3
    ln_ah = lambda u: u + 0.5 * math.log(8 * math.pi / 3 * (rad(math.exp(u)) + mat(math.exp(u)) + rho_l))
    # a_QG from total density = rho_QG (radiation dominates there)
    lo, hi = -200.0, 0.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        tot = rad(math.exp(mid)) + mat(math.exp(mid)) + rho_l
        lo, hi = (mid, hi) if tot > rho_qg else (lo, mid)
    u_qg = 0.5 * (lo + hi)
    u_guess = math.log((rho_eq / (2 * rho_l)) ** (1 / 3))
    res = minimize_scalar(ln_ah, bounds=(u_guess - 3, u_guess + 3), method="bounded", options={"xatol": 1e-12})
    return (2 / (3 * math.pi)) * (ln_ah(u_qg) - res.fun)


def amp_prefactor(w: float = 1 / 3) -> float:
    return math.sqrt(4 / (3 * math.pi)) * math.sqrt(3 * math.sqrt(w) * (6 * w + 5) / (4 * (3 * w + 5) ** 2))


def amplitude(nu: float, c1: float = 1.0, w: float = 1 / 3) -> float:
    return c1 * amp_prefactor(w) / nu


def report() -> dict:
    rl, req = densities()
    nu = nu_from_lambda(rl, req)
    a_obs = math.sqrt(math.exp(PLANCK18["ln1e10as"]) * 1e-10)
    c1 = a_obs * nu / amp_prefactor()
    nu_a = amp_prefactor() / a_obs
    return {"rho_lambda": rl, "rho_eq": req, "nu": nu, "A_obs": a_obs, "c1_needed": c1, "nu_from_A_c1_1": nu_a,
            "rhoL_ratio_c1_1": rho_lambda(nu_a, req) / rl, "ic_closed": ic_closed(rl, req, nu),
            "ic_numeric": ic_numeric(rl, req, nu),
            "ns1_sigma": {k: (1 - m) / s for k, (m, s) in NS_DATA.items()},
            "dex_span_c1_0p5_2": 6 * math.log10(4)}


if __name__ == "__main__":  # pragma: no cover
    print(report())
