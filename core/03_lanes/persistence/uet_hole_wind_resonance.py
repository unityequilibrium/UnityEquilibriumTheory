"""Wave ZR1 (topic 0.2): can Zhang et al.'s whistler resonance give the hole's shocked wind fast e-p coupling?

Question (author 2026-12-05, "คำนวณเลย" after the e-p coupling data map): Zhang et al. 2025 found faster-than-Coulomb
ion-electron exchange in magnetized collisionless shocks. Does their mechanism apply to the hole's reverse shock, and
if it did, how much more of the wind would be burned?

Field (passages read unless marked):
- Zhang et al. 2025 (arXiv 2504.17774): quasi-parallel, moderate Alfven Mach shocks; "10-20% of upstream ions are
  reflected" and counter-stream with the incoming ions over ~100 ion inertial lengths; runs with relative drift
  12.5 v_A (M_A = 1.875 / -10.625 and +-6.25), beta ~ 1, mass ratio 400 and 1836; ion MHD waves co-drift at
  V_d cos(theta_k) and resonate with electron whistlers; electrons heated in ~10 ion gyro-times, after which the drive
  is spent ("slowly-evolving stage"); "magnetization is a necessary condition".
- Giannios & Spruit 2006 sec. 2.1: toroidal and poloidal fields are comparable at the light cylinder / Alfven radius;
  beyond it B_phi ~ 1/r and B_r ~ 1/r^2.
- Cold whistler dispersion omega = k^2 c^2 omega_ce cos(theta)/(omega_pe^2 + k^2 c^2) [recall, textbook].
- Maxwell-Juttner averages <(gamma beta)^2> = 3 theta K3/K2 and mean kinetic energy K1/K2 + 3 theta - 1 [recall,
  textbook]; the first-order form reduces to FGQ eq. 10 used in WC2 (checked in the tests).
Mapping (AI): the WH1 wind arriving at r_h; launch radius r0 taken as the Alfven radius; specular reflection gives a
relative ion drift ~2 V_sh; "Zhang applies" is modelled as electrons taking a share q of the shock heat at once.

Derivation [AI derivation; checked in core/05_tests/physics/test_hole_wind_resonance.py]
1. Geometry: B_r/B_phi = (r0/r) sqrt(s0/s(r)) v(r)/v0 along the WH1 solution. Ideal coasting gives r0/r; kink
   dissipation raises it by sqrt(s0/s). At r_h: 4.5e-4 (ideal 4.5e-5), so theta_Bn = 90 deg - 0.03 deg: the reverse
   shock is perpendicular, not quasi-parallel. A local patch is quasi-parallel (theta_Bn < 45 deg) only where a
   fluctuating normal field beats B_phi; for Gaussian delta B_n with rms eps B_phi the area share is
   erfc(1/(sqrt2 eps)): 0.09% (eps = 0.3), 4.6% (0.5), 32% (1).
2. Drift window: whistler phase speed in units of v_A is (k d_e) sqrt(m_p/m_e) cos/(1 + (k d_e)^2), at most
   sqrt(m_p/m_e)/2 = 21.4 at k d_e = 1. Zhang's 12.5 is inside. The hole's wind (sigma_w = 0.0065, M_A = 12.4) gives a
   reflected-ion drift ~2 M_A = 24.8, at or just past the edge (the backward magnetosonic offset lowers it by order
   v_A, so the margin is within the roughness of the 2 V_sh estimate).
3. If electrons did take q = 1/2 at the shock: T_e = T_sh = 2.4e10 K (theta_e = 4), and their relativistic
   inverse-Compton time at r_h is 0.03 of the flow time r_h/sigma, so that half is burned at once. Protons keep
   the other half and lose it by Coulomb + Compton (WC2 equations, v_in = 0.153c, WH1 density):
       burned share         r_h (34 pc)   100 pc   1 kpc     90%-burned radius   50%-burned radius
       Coulomb only (q = 0)     0.71        0.29     0.018        22 pc               55 pc
       at-shock equal (q=1/2)   0.91        0.68     0.51         35 pc               everywhere
   Reading (AI inference): even at full strength the mechanism heats electrons only at the shock, so it adds one
   half that is burned at once; it does not move proton heat afterwards. Far out (1 kpc) the shell would be about
   half burned instead of nearly kept.

Where it fails: the drift estimate (2 V_sh) and the eps model of fluctuating fields are AI choices; Zhang's runs are
2-D, beta ~ 1, non-relativistic electrons, while here theta_e ~ 4; Coulomb coupling uses Spitzer's non-relativistic
form (WC1/WC2) even when electrons are hot; quasi-perpendicular electron heating (a separate literature) is not
modelled. Not UET-distinct; no data.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from math import erfc, log, sqrt

from scipy.integrate import solve_ivp
from scipy.optimize import brentq
from scipy.special import kve

wc = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_cooling")
cp = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_coupling")
wh = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_heated")

MASS_RATIO = wc.M_P / wc.M_E


# --- 1. geometry of the reverse shock -------------------------------------------------------------------------
def field_tilt(r: float, sol, w) -> float:
    """B_r / B_phi at r for the WH1 wind, with B_r = B_phi at the launch (Alfven) radius r_A = r0 (AI choice).

    B_r = B_phi(r0) (r0/r)^2 and B_phi = Phi/(v r) with Phi^2 = s Mdot, so
    B_r/B_phi = (r0/r) * sqrt(s0/s(r)) * v(r)/v0."""
    v0, s0 = sol.sol(log(w.r0))[:2]
    v, s = sol.sol(log(r))[:2]
    return (w.r0 / r) * sqrt(s0 / s) * v / v0


def quasi_parallel_fraction(eps: float) -> float:
    """Share of the shock surface with theta_Bn < 45 deg when a Gaussian normal component delta B_n with rms
    eps * B_t is added to a purely tangential field B_t: P(|delta B_n| > B_t) (AI model)."""
    return erfc(1.0 / (sqrt(2.0) * eps))


# --- 2. drift against the whistler window ----------------------------------------------------------------------
def whistler_phase_speed(kde: float, cos_theta: float, mass_ratio: float = MASS_RATIO) -> float:
    """Cold whistler (omega_ci << omega << omega_ce), in units of v_A: (k d_e) sqrt(m_p/m_e) cos / (1 + (k d_e)^2)."""
    return kde * sqrt(mass_ratio) * cos_theta / (1.0 + kde**2)


def whistler_max_phase_speed(mass_ratio: float = MASS_RATIO) -> float:
    return 0.5 * sqrt(mass_ratio)


def reflected_drift(sigma_w: float) -> float:
    """Relative drift of specularly reflected and incoming ions, ~2 V_sh, in units of upstream v_A (AI estimate)."""
    return 2.0 / sqrt(sigma_w)


# --- 3. relativistic electrons (Maxwell-Juttner) ---------------------------------------------------------------
def mj_p2(theta: float) -> float:
    """<(gamma beta)^2> = 3 theta K3(1/theta)/K2(1/theta)."""
    x = 1.0 / theta
    return 3.0 * theta * kve(3, x) / kve(2, x)


def mj_kinetic(theta: float) -> float:
    """Mean kinetic energy per electron over m_e c^2: K1/K2 + 3 theta - 1."""
    x = 1.0 / theta
    return kve(1, x) / kve(2, x) + 3.0 * theta - 1.0


def t_compton_rel(theta: float, u_ph: float) -> float:
    """Electron kinetic energy over inverse-Compton power (4/3) sigma_T c U <(gamma beta)^2> (Thomson regime)."""
    return mj_kinetic(theta) * wc.M_E * wc.C**2 / ((4.0 / 3.0) * wc.SIGMA_T * wc.C * u_ph * mj_p2(theta))


# --- 4. what an at-shock equalization would burn ---------------------------------------------------------------
def proton_loss(lum, r, v_s, v_in, v0, q, t_end):
    """Share of the proton heat (T_p0 = 2 (1-q) T_sh) lost by t_end through WC2's Coulomb + Compton equations,
    electrons starting at (m_e/m_p) T_p0 after dumping their share q. Density from the launch mass flux (WH1)."""
    n_p = wc.n_shocked(lum, r, v_s, v_in) * (v_in / v0)
    u_ph = wc.u_photon(lum, r)
    tp0 = 2.0 * (1.0 - q) * wc.t_shock(v_in)
    h0 = (1.0 + wc.M_E / wc.M_P) * tp0
    sol = solve_ivp(cp.rhs, (0.0, t_end), [wc.M_E / wc.M_P * tp0, tp0], args=(n_p, u_ph),
                    method="LSODA", rtol=1e-9, atol=1.0)
    te, tp = sol.y[:, -1]
    return 1.0 - (te + tp) / h0


def burned_share(r, q, sigma=200.0 * wc.KM, v_in=None, v0=0.1 * wc.C):
    """q burned at once by electrons, the rest as protons manage within the flow time r / v_s (v_s = sigma)."""
    lum = wc.luminosity(wc.m_sigma(sigma))
    v_in = v0 if v_in is None else v_in
    return q + (1.0 - q) * proton_loss(lum, r, sigma, v_in, v0, q, r / sigma)


def radius_for_share(target, q, sigma=200.0 * wc.KM, v_in=None, v0=0.1 * wc.C):
    f = lambda lr: burned_share(10.0**lr, q, sigma, v_in, v0) - target  # noqa: E731
    return 10.0 ** brentq(f, log(0.1 * wc.PC, 10), log(1e5 * wc.PC, 10), xtol=1e-10)


@dataclass
class Numbers:
    tilt_at_r_h: float
    tilt_ideal_at_r_h: float
    qpar_fraction_eps_0p3: float
    qpar_fraction_eps_0p5: float
    qpar_fraction_eps_1: float
    reflected_drift_va: float
    whistler_max_va: float
    zhang_relative_drift_va: float
    theta_e_equal: float
    t_compton_equal_over_flow: float
    r90_coulomb_pc: float
    r90_equal_pc: float
    r50_coulomb_pc: float
    burned_at_r_h_coulomb: float
    burned_at_r_h_equal: float
    burned_at_1kpc_coulomb: float
    burned_at_1kpc_equal: float


def report() -> Numbers:
    sig = 200.0 * wc.KM
    w = wh.make_wind()
    rh = wc.r_influence(wc.m_sigma(sig), sig)
    sol = wh.integrate(w, rh)
    st = wh.state_at(w, rh, sol)
    v_in = st["v_over_c"] * wc.C
    lum = wc.luminosity(wc.m_sigma(sig))
    t_eq = wc.t_shock(v_in)  # T_e = T_p = T_sh if shared equally (non-relativistic counting)
    th = wc.K_B * t_eq / (wc.M_E * wc.C**2)
    tc = t_compton_rel(th, wc.u_photon(lum, rh)) / (rh / sig)
    kw = dict(sigma=sig, v_in=v_in, v0=w.v0)
    return Numbers(field_tilt(rh, sol, w), w.r0 / rh, quasi_parallel_fraction(0.3), quasi_parallel_fraction(0.5),
                   quasi_parallel_fraction(1.0), reflected_drift(st["sigma_w"]), whistler_max_phase_speed(), 12.5,
                   th, tc, radius_for_share(0.9, 0.0, **kw) / wc.PC, radius_for_share(0.9, 0.5, **kw) / wc.PC,
                   radius_for_share(0.5, 0.0, **kw) / wc.PC, burned_share(rh, 0.0, **kw), burned_share(rh, 0.5, **kw),
                   burned_share(1e3 * wc.PC, 0.0, **kw), burned_share(1e3 * wc.PC, 0.5, **kw))


if __name__ == "__main__":
    print(report())
