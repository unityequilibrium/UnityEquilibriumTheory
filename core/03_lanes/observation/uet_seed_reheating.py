"""Wave RH1 (topic 0.26): what does the one-slot seed (mu = 1) fix about inflation, and which counts survive n_s?

Question (author, plan LAMBDA_LINE_PLAN_2026-12-09.md, "คำนวณเลยทั้งหมด"): SC1 found that mu = 1 gives the inflation
scale 1.46e15 GeV only for instant reheating; longer reheating raises it. What does the count fix that does not
depend on reheating, and what does that say about inflation models and about the slot rules of SR1, HE1 and BT1?

Established models used:
- Padmanabhan's count as coded in SC1 (`uet_seed_count_inflation.py`): ln(a_end H_inf r_max / H0) = 6 pi^2 mu.
- Number of e-folds between pivot exit and the end of inflation, N_* = ln(a_end H_* / k_*), k_* = 0.05 / Mpc
  (standard definition, e.g. Liddle & Leach 2003 [recall]); here H_* = H_inf (SC1's V at exit = rho_inf).
- Slow-roll attractor class (Starobinsky R^2, Higgs inflation, alpha-attractors): n_s = 1 - 2/N_*, and for
  Starobinsky r = 12/N_*^2 (standard [recall]); small-field quartic hilltop n_s = 1 - 3/N_* [recall].
- Data [recall, not opened]: Planck 2018 n_s = 0.9649 +- 0.0042; ACT DR6 with Planck, lensing and DESI (P-ACT-LB)
  n_s = 0.9743 +- 0.0034.

[AI derivation; checked in core/05_tests/physics/test_seed_reheating.py]
1. The count fixes a_end H_inf, so N_* = 6 pi^2 mu - ln r_max - ln(k_* / a_0 H_0) whatever the reheating:
   N_* = 53.68 at mu = 1. Reheating trades only between V and T_rh (for w = 0, T_rh ~ r^(-1/2)).
   If H at pivot exit differs from H at the end, N_* shifts by (1/2) ln(V_* / rho_end) (+1.15 for a ratio of 10).
2. Attractor class at mu = 1: n_s = 0.9627, 0.5 sigma from Planck 2018 but 3.4 sigma below P-ACT-LB.
   2 sigma windows in mu (attractor class): Planck 2018 0.870-1.358; P-ACT-LB 1.133-1.880.
   With SR1's bounds (mu <= 1.038 for w <= 1/3, <= 1.276 with kination), P-ACT-LB would leave the attractor
   class only mu = 1.133-1.276 and only with a stiff (kination) phase after inflation.
3. Starobinsky at mu = 1: r = 4.16e-3 (within LiteBIRD's reach), which the count allows only with matter-like
   reheating ending at T_rh = 1.9e13 GeV.
4. Bit rules: N_* = 37.2 (mu = 0.721) and 15.8 (mu = 0.361) give n_s = 0.946 and 0.874 in the attractor class,
   outside both data sets. Translated with HE1 (mu eta = 1/2), Planck 2018 leaves eta = 0.37-0.57 k T per slot:
   of the candidate energies only one classical quadratic degree of freedom (1/2 k T) survives.

What this does NOT fix: the inflation model; n_s outside slow-roll classes. The P-ACT-LB tension is reported, not
decided: the data values are AI-recalled and would need a Test Card with the papers read. Not UET-distinct.
"""

from __future__ import annotations

import importlib
import math

sc1 = importlib.import_module("core.03_lanes.observation.uet_seed_count_inflation")

MPC_GEV_INV = 3.0856775814913673e22 / 1.973269804e-16   # 1 Mpc in GeV^-1 (hbar c = 1.973e-16 GeV m)
K_PIVOT = 0.05 / MPC_GEV_INV                            # GeV
G_RH = 106.75
NS_DATA = {"Planck2018": (0.9649, 0.0042), "P-ACT-LB": (0.9743, 0.0034)}


def _rmax() -> float:
    return sc1.rmax_numeric(sc1.OMEGA_M, sc1.OMEGA_R)


def n_star(mu: float = 1.0) -> float:
    """Closed form: N_* = 6 pi^2 mu - ln r_max - ln(k_* / H0)."""
    return 6.0 * math.pi ** 2 * mu - math.log(_rmax()) - math.log(K_PIVOT / sc1.H0_GEV)


def n_star_forward(mu: float, x: float, w: float) -> float:
    """Second route: build a_end and H_inf from the history that satisfies the count, then ln(a_end H / k)."""
    g = sc1.g_factor()
    v4 = sc1.inflation_scale(_rmax(), mu=mu, gfac=g, x=x, w=w)
    rho_inf = v4 ** 4
    h_inf = math.sqrt(rho_inf / 3.0) / sc1.M_P
    a_rh = (sc1.rho_r0(sc1.OMEGA_R) / (x * rho_inf)) ** 0.25 * g
    a_end = a_rh * x ** (1.0 / (3.0 * (1.0 + w)))
    return math.log(a_end * h_inf / K_PIVOT)


def ns_class(n: float, p: float = 2.0) -> float:
    return 1.0 - p / n


def mu_of_nstar(n: float) -> float:
    return 1.0 + (n - n_star(1.0)) / (6.0 * math.pi ** 2)


def mu_window(data: str, p: float = 2.0, nsig: float = 2.0) -> tuple[float, float]:
    c, s = NS_DATA[data]
    n_lo, n_hi = p / (1.0 - (c - nsig * s)), p / (1.0 - (c + nsig * s))
    return mu_of_nstar(n_lo), mu_of_nstar(n_hi)


def tension(mu: float, data: str, p: float = 2.0) -> float:
    c, s = NS_DATA[data]
    return (ns_class(n_star(mu), p) - c) / s


def x_for_scale(v4: float, mu: float = 1.0, w: float = 0.0) -> float:
    """Reheating ratio x = rho_rh / rho_inf that makes the count give inflation scale v4."""
    g = sc1.g_factor()
    v_inst = sc1.inflation_scale(_rmax(), mu=mu, gfac=g, x=1.0, w=w)
    e = 1.0 / (3.0 * (1.0 + w)) - 0.25
    return math.exp((math.log(v_inst) - math.log(v4)) / e)


def t_reheat(v4: float, x: float, g: float = G_RH) -> float:
    return (30.0 * x * v4 ** 4 / (math.pi ** 2 * g)) ** 0.25


def v4_of_r(r: float) -> float:
    return (r * 1.5 * math.pi ** 2 * sc1.A_S * sc1.M_P ** 4) ** 0.25


def starobinsky(mu: float = 1.0) -> dict:
    n = n_star(mu)
    r = 12.0 / n ** 2
    v4 = v4_of_r(r)
    x = x_for_scale(v4, mu, 0.0)
    return {"N_star": n, "r": r, "n_s": ns_class(n), "V14": v4, "x": x, "T_rh": t_reheat(v4, x)}


def report() -> dict:
    eta = lambda m: 0.5 / m
    pl = mu_window("Planck2018")
    return {
        "N_star_mu1": n_star(1.0), "ns_attractor_mu1": ns_class(n_star(1.0)),
        "tension_planck_mu1": tension(1.0, "Planck2018"), "tension_pact_mu1": tension(1.0, "P-ACT-LB"),
        "mu_window_planck": pl, "mu_window_pact": mu_window("P-ACT-LB"),
        "mu_window_planck_hilltop": mu_window("Planck2018", p=3.0),
        "eta_window_planck": (eta(pl[1]), eta(pl[0])),
        "starobinsky_mu1": starobinsky(1.0),
        "bits": {m: {"N_star": n_star(m), "n_s": ns_class(n_star(m))} for m in (1 / (2 * math.log(2)),
                                                                              1 / (4 * math.log(2)))},
    }


if __name__ == "__main__":  # pragma: no cover
    import json
    print(json.dumps(report(), indent=1, default=str))
