"""Wave WC2 (topic 0.2): how fast must heat move from protons to electrons for the hole's wind to be burned far out?

Question (author 2026-12-04, "คำนวณเลย" after the electron-heating field map): WC1 (`C_HOLE_WIND_COOLING`) found
the wind is burned out to ~33 pc if heat reaches electrons by Coulomb collisions only (Faucher-Giguere & Quataert
2012, FGQ) and to ~885 pc if electrons stay as hot as protons (King 2003). The field map
`topics/0.2_Black_Hole_Physics/Doc/LITERATURE_MAP_ELECTRON_HEATING_2026-12-04.md` found no measured downstream
coupling rate. This wave does not guess one. It asks what rate, and what plasma beta, each picture needs.

Field:
- FGQ 2012 sec. 2.2 (passages read): two-temperature equations (12)-(13), with the Compton exchange of eq. (10)
  including its first relativistic correction (1 + 5/2 theta_e).
- Kawazura, Barnes & Schekochihin 2019 (PNAS; arXiv 1807.07702, passages read), fitting formula (2), valid over
  beta_i = 0.1-100:
      Q_i / Q_e = 35 / (1 + (beta_i / 15)^(-1.4) exp(-0.1 T_e / T_i)).
  Their text: a "runaway increase of T_i/T_e can be envisioned if T_e is capped by, e.g., radiative cooling".
- Begelman & Chiueh 1988 (abstract): an instability may couple faster than Coulomb, but only in strong small-scale
  turbulence; no rate given.
- Yuan et al. 2006 (abstract): one-temperature hot accretion flows fail the Sgr A* and XTE J1118+480 spectra.

Model [AI derivation; checked in core/05_tests/physics/test_hole_wind_coupling.py]
1. Coupling boost A: replace t_ei by t_ei / A in FGQ eqs. (12)-(13); A = 1 is Coulomb.
   On the electron plateau (Coulomb heating = Compton cooling), T_e^eq grows as A^(2/5) and the proton cooling time
   t_ei(T_e^eq)/A falls as A^(-2/5). Every rate in the equations scales as 1/R^2 at fixed L, v_s, v_in
   (n_p and U_ph both go as R^-2), so any cooling time from them goes exactly as R^2. Hence R_C = R0^2 / (v_s t(R0)).
   On the plateau R_C grows as A^(2/5), so reaching radius R needs A ~ (R / R_C,Coulomb)^(5/2). Burning is
   measured by the half-life of the total heat T_e + T_p (sharing heat with electrons is not burning).
   The integrated value is used because the electrons become relativistic as A grows.
2. Turbulence channel: electrons are kept cold by Compton cooling (T_e/T_i << 1), so whatever turbulent heat
   electrons receive is burned. The burned share of turbulent dissipation is 1 / (1 + Q_i/Q_e), set by beta_i alone.
   It is 1/2 at beta_i = 15 * 34^(-1/1.4) = 1.2.
   beta_i = 8 pi n_p k T_p / B^2, so the field needed for beta_i = 1.2 in the shocked wind is computed, not assumed.

3. Numbers at sigma = 200 km/s (M_sigma = 3.1e8 M_sun, r_h = 34 pc, v_s = sigma), burning = half-life of T_e + T_p:
       Coulomb only (A = 1):            R_C = 73 pc  (WC1's 33 pc used FGQ's eq. 17 e-fold time, non-relativistic;
                                                      the same integration non-relativistic gives 44 pc)
       full coupling (A -> infinity):   R_C = 365 pc (ceiling: the protons' heat must also leave through electrons;
                                                      King's eq. 15 gives 885 pc from the electrons' own energy)
       half way from 73 to 365 pc needs A = 19; 90% of the way needs A = 224.
   Turbulence: burned share 0.97 at beta_i = 0.1, 0.03 at beta_i = 100, one half at beta_i = 1.2. beta_i = 1.2 in the
   shocked wind needs B = 0.075 G at 73 pc and 0.015 G at 365 pc, a field holding about as much energy as the heat.
   Reading (AI inference): any collisionless coupling at least ~20 times Coulomb moves the burned zone to a few
   hundred pc (5-10 r_h); turbulence helps burn only if the shocked wind is magnetically dominated (beta_i ~ 1).
   Neither rate nor field is known: they are the next research questions, not values set here.

Field values borrowed as in WC1 (eta = 0.1, tau = 1, ln Lambda = 40, T_X = 2e7 K,
v_s = sigma is the AI choice from WC1).

Where it fails: the boost A is a stand-in for any collisionless coupling, not a mechanism. Kawazura's formula covers
Alfvenic turbulence only (compressive driving adds ion heating) and was not fitted at T_e/T_i << 0.1. How much of the
bubble energy is turbulent, and how fast it dissipates, is not modelled. Relativistic Compton is first-order only.
Not UET-distinct; no data.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from math import pi, sqrt

from scipy.integrate import solve_ivp
from scipy.optimize import brentq

wc = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_cooling")

M_E, M_P, K_B, C, SIGMA_T = wc.M_E, wc.M_P, wc.K_B, wc.C, wc.SIGMA_T
KM, PC, YR = wc.KM, wc.PC, wc.YR


def compton_exchange(t_e: float, n_p: float, u_ph: float, t_x: float = wc.T_X) -> float:
    """FGQ eq. (10): energy per volume per time from electrons to photons, first relativistic correction kept."""
    th_e = K_B * t_e / (M_E * C**2)
    th_x = K_B * t_x / (M_E * C**2)
    return 4.0 * u_ph * SIGMA_T * n_p * C * (th_e - th_x) * (1.0 + 2.5 * th_e - 2.0 * pi**2 * th_x)


def rhs(t, y, n_p, u_ph, boost=1.0, t_x=wc.T_X, ln_lambda=wc.LN_LAMBDA, relativistic=True):
    """FGQ eqs. (12)-(13) without free-free, with coupling rate multiplied by boost."""
    t_e, t_p = y
    if relativistic:
        comp = compton_exchange(t_e, n_p, u_ph, t_x)
    else:
        comp = 4.0 * u_ph * SIGMA_T * n_p * C * K_B * (t_e - t_x) / (M_E * C**2)
    coup = boost * (t_p - t_e) / wc.t_ei(n_p, t_e, t_p, ln_lambda)
    return [-2.0 * comp / (3.0 * K_B * n_p) + coup, -coup]


def half_time(lum, r, v_s, v_in, boost=1.0, relativistic=True, rtol=1e-9, t_x=wc.T_X):
    """Time for the shocked wind to lose half its heat (T_e + T_p), from T_p0 = 2 T_sh, T_e0 = (m_e/m_p) T_p0.

    The sum is used, not T_p alone: with fast coupling the protons give half their heat to the electrons at once,
    and that sharing is not burning."""
    n_p = wc.n_shocked(lum, r, v_s, v_in)
    u_ph = wc.u_photon(lum, r)
    tp0 = 2.0 * wc.t_shock(v_in)
    h0 = (1.0 + M_E / M_P) * tp0
    ev = lambda t, y, *a: y[0] + y[1] - 0.5 * h0  # noqa: E731
    ev.terminal = True
    t_end = 50.0 * wc.t_cool_two_temp(lum, r, v_s, v_in)
    sol = solve_ivp(rhs, (0.0, t_end), [M_E / M_P * tp0, tp0], args=(n_p, u_ph, boost, t_x, wc.LN_LAMBDA,
                    relativistic), method="LSODA", rtol=rtol, atol=1.0, events=ev)
    return float(sol.t_events[0][0])


def burn_radius(sigma, boost=1.0, v_s=None, eta=wc.ETA, relativistic=True):
    """R_C where the proton half-cooling time equals R / v_s, at M = M_sigma, using the exact R^2 scaling."""
    v_s = sigma if v_s is None else v_s
    lum = wc.luminosity(wc.m_sigma(sigma))
    r0 = PC
    return r0**2 / (v_s * half_time(lum, r0, v_s, eta * C, boost, relativistic))


def boost_needed(sigma, r_target, v_s=None):
    """Coupling boost A for which the burned zone reaches r_target."""
    f = lambda la: burn_radius(sigma, 10**la, v_s) / r_target - 1.0  # noqa: E731
    return 10 ** brentq(f, 0.0, 8.0, xtol=1e-10)


def heating_ratio(beta_i: float, te_over_ti: float = 0.0) -> float:
    """Kawazura et al. 2019 eq. (2): Q_i / Q_e."""
    return 35.0 / (1.0 + (beta_i / 15.0) ** (-1.4) * 2.718281828459045 ** (-0.1 * te_over_ti))


def burned_share(beta_i: float, te_over_ti: float = 0.0) -> float:
    return 1.0 / (1.0 + heating_ratio(beta_i, te_over_ti))


def beta_half() -> float:
    return brentq(lambda b: burned_share(b) - 0.5, 1e-3, 1e3, xtol=1e-14)


def field_for_beta(beta_i, lum, r, v_s, v_in):
    """B (gauss) giving proton beta beta_i in the shocked wind: beta_i = 8 pi n_p k T_p / B^2, T_p = 2 T_sh."""
    n_p = wc.n_shocked(lum, r, v_s, v_in)
    return sqrt(8.0 * pi * n_p * K_B * 2.0 * wc.t_shock(v_in) / beta_i)


def burn_radius_ceiling(sigma, v_s=None):
    """Full coupling limit (boost 1e8): one temperature, heat drained through the electrons."""
    return burn_radius(sigma, 1e8, v_s)


def boost_for_fraction(sigma, frac, v_s=None):
    """Boost A at which the burned zone reaches frac of the way from Coulomb-only to the full-coupling ceiling."""
    r1, rc = burn_radius(sigma, 1.0, v_s), burn_radius_ceiling(sigma, v_s)
    return boost_needed(sigma, r1 + frac * (rc - r1), v_s)


@dataclass
class Numbers:
    r_c_coulomb_pc: float
    r_c_ceiling_pc: float
    r_influence_pc: float
    r_c_king_eq15_pc: float
    boost_half_way: float
    boost_90_percent: float
    beta_half: float
    burned_share_beta_0p1: float
    burned_share_beta_100: float
    field_beta_half_at_r_c_coulomb_gauss: float
    field_beta_half_at_ceiling_gauss: float


def report(sigma_kms: float = 200.0) -> Numbers:
    s = sigma_kms * KM
    m = wc.m_sigma(s)
    lum = wc.luminosity(m)
    r1, rc = burn_radius(s), burn_radius_ceiling(s)
    bh = beta_half()
    return Numbers(r1 / PC, rc / PC, wc.r_influence(m, s) / PC, wc.r_c_one_temp(s) / PC,
                   boost_for_fraction(s, 0.5), boost_for_fraction(s, 0.9), bh, burned_share(0.1), burned_share(100.0),
                   field_for_beta(bh, lum, r1, s, wc.ETA * C), field_for_beta(bh, lum, rc, s, wc.ETA * C))


if __name__ == "__main__":
    print(report())
