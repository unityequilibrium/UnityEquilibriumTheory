"""Wave WH1 (topic 0.2): where does the proton heat of the dissipated magnetic wind go before and at the bubble?

Question (author 2026-12-05, "คำนวณเลย" after "Proton heat in bubble"): WD1 (`C_HOLE_WIND_DISSIPATION`) found that
a magnetically launched wind (sigma_w = 1) loses its field to kink within about a parsec, and that electrons take only
0.19 of the released heat. Where does the proton heat go on the way out, and what arrives at the bubble?

Field:
- Dissipating Poynting-dominated outflows accelerate: dissipation "steepens the radial decrease of magnetic
  pressure ... allowing the magnetic pressure gradient to accelerate the flow" (Giannios & Spruit 2006, sec. 1,
  passages read; Drenkhahn & Spruit 2002 [recall]). GS06 eqs. 14-16 (passages read) are the relativistic form of the
  equations used here; this wave writes their non-relativistic two-temperature version.
- Kink rate and Rowan et al. 2017 heating split as in WD1; Compton exchange FGQ eq. 10 and Spitzer coupling FGQ eq. 7
  as in WC1/WC2; reverse shock as in WM1; burn radius as in WC2.
Mapping (AI): "burned / kept" as before. AI choices: launch at r0 = 100 r_g with v0 = 0.1c, mass flux Mdot = L/(v0 c)
(the WC1 tau = 1 value), launch temperature 1e4 K, cone half-angle theta = 1 rad, Rowan's reconnection split used
for kink heating, start just on the super-fast side (sigma0 = 0.999; results converge as sigma0 -> 1).

Derivation [AI derivation; checked in core/05_tests/physics/test_hole_wind_heated.py]
1. Steady radial wind, gamma = 5/3, toroidal field B = Phi/(v r). The kink sink d(Phi)/dr = -B v_A/theta
   (GS06 eq. 14, gamma = 1) and Poynting's theorem give the Joule heating Q = B^2/(4 pi t_k): exactly half of the
   Poynting flux lost to the sink becomes heat; the other half is work done by the magnetic force on the flow.
2. Per unit mass, with u_e, u_p the internal energies (n_e = n_p = rho/m_p):
       u_s' = q_s Q/(rho v) - cooling_s +- coupling + (2/3) u_s (rho'/rho),   rho'/rho = -2/r - v'/v,
       v' (v^2 - c_s^2 - v_A^2)/v = (1/3) Q/(rho v) + (2/3) Lambda_e/(rho v) + (20/9)(u_e + u_p)/r,
   which conserve v^2/2 + (5/3)(u_e + u_p) + v_A^2 + E_rad (Bernoulli). The flow is singular at the fast speed;
   Michel's wind sits there (WM1), and heating and dissipation push it to the super-fast side and accelerate it.
3. At r_h the wind meets the bubble's reverse shock with the residual sigma_w (WM1 jump); WC2's burn radius is
   recomputed for the new arrival speed.
4. Numbers (report(), sigma = 200 km/s, r_h = 34 pc; shares of the launch energy per unit mass):
       proton heat peaks at 1.1% of the energy right at launch and is 0.10% at r_h: the heat is turned into motion
         at once, as adiabatic expansion and magnetic work accelerate the wind from 0.10c to 0.153c
       at r_h: motion 78%, field 1.0%, heat 0.13%, radiated 21% (Mach 43, sigma_w = 0.0065)
       radiated: 21% with Coulomb coupling, 4.2% without. The direct electron share is small (only half the lost
         field becomes heat, and electrons take 0.19 of it); most of the burning is protons giving heat to electrons
         by Coulomb collisions in the dense inner wind (< 0.01 pc). This corrects WD1's "about a fifth burned
         directly": directly by electrons it is about 4%.
       theta = pi/2: radiated 20%, sigma_w = 0.013; theta = 0.3: radiated 23%, sigma_w = 0.0008
       reverse shock (sigma_w = 0.0065): heats 88% of the arriving energy, beta = 14, turbulence burns 5.6%
       WC2 burn radius: 73 pc at 0.1c becomes 55 pc at 0.153c (launch mass flux) or 45 pc (FGQ's Mdot v = L/c)
   Reading (AI inference): the magnetic wind does not keep its proton heat; it turns it into speed and arrives at the
   bubble as a fast, weakly magnetized wind, i.e. the same problem as a radiation-driven wind (WC1/WC2) but faster,
   so its burned zone is about a quarter to two fifths smaller. About a fifth of the energy is burned on the way,
   and that fifth depends on the launch density (Coulomb coupling), which is an AI choice here.

Where it fails: jet kink rate applied to a wide wind; Rowan's reconnection split used for kink heating; the launch
mass flux, radius and temperature are AI choices and the burned fifth scales with the inner density; first-order
relativistic Compton only, while electrons reach ~1e9-1e10 K near launch; radial flow only (no collimation). The
bubble's own evolution after the shock is WC2's problem and is not redone here. Side finding (AI, numerical): with
no dissipation, Compton heating by the quasar light (T_X) alone decelerates a near-Michel wind (sigma0 = 0.99) back to
the fast point within ~3e-7 pc of launch, where the steady solution ends; dissipation is what keeps it super-fast. Not UET-distinct; no data.
"""

from __future__ import annotations

import importlib
from dataclasses import dataclass
from math import exp, log, pi, sqrt

from scipy.integrate import solve_ivp

wc = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_cooling")
cp = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_coupling")
wm = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_magnetization")
wd = importlib.import_module("core.03_lanes.persistence.uet_hole_wind_dissipation")

T_LAUNCH = 1.0e4  # K, cold launch (AI choice; its energy is ~1e-6 of the flow's)


@dataclass
class Wind:
    lum: float
    mdot: float
    r0: float
    v0: float
    sigma0: float
    theta: float = 1.0
    coupling: bool = True
    t_x: float = wc.T_X


def make_wind(sigma_kms: float = 200.0, v_over_c: float = 0.1, sigma0: float = 0.999, theta: float = 1.0,
              coupling: bool = True, t_x: float = wc.T_X) -> Wind:
    s = sigma_kms * wc.KM
    m = wc.m_sigma(s)
    lum = wc.luminosity(m)
    v0 = v_over_c * wc.C
    mdot = wc.TAU * lum / (v0 * wc.C)  # launch mass flux as in WC1 (AI choice)
    return Wind(lum, mdot, wd.launch_radius(m), v0, sigma0, theta, coupling, t_x)


def _u(t: float) -> float:
    return 1.5 * wc.K_B * t / wc.M_P


def _t(u: float) -> float:
    return 2.0 * u * wc.M_P / (3.0 * wc.K_B)


def terms(r: float, y, w: Wind):
    """Returns v', s', u_e', u_p', E_rad' (all d/dr) for y = [v, s, u_e, u_p, E_rad].

    s = Phi^2 / Mdot with Phi = v r B, so the Poynting energy per unit mass is s / v = v_A^2."""
    v, s, ue, up, _ = y
    va = sqrt(s / v)
    qm = (s / v) * va / (w.theta * r * v)  # heating per unit mass per unit length, B^2/(4 pi t_k) / (rho v)
    ds = -2.0 * s * va / (w.theta * v * r)  # GS06 eq. 14 in flux form
    n = w.mdot / (4.0 * pi * r**2 * v * wc.M_P)
    u_ph = wc.u_photon(w.lum, r)
    te, tp = _t(ue), _t(up)
    lam = cp.compton_exchange(te, n, u_ph, w.t_x) / (n * wc.M_P * v)
    coup = (up - ue) / (v * wc.t_ei(n, te, tp)) if w.coupling else 0.0
    s_w = va**2 / wc.C**2
    beta_i = min((4.0 / 3.0) * up / va**2, 1.0 / (4.0 * s_w))
    qe = wd.rowan_qe(beta_i, s_w)
    uu = ue + up
    den = v - (10.0 / 9.0) * uu / v - s / v**2
    dv = ((1.0 / 3.0) * qm + (2.0 / 3.0) * lam + (20.0 / 9.0) * uu / r) / den
    dlnrho = -2.0 / r - dv / v
    due = qe * qm - lam + coup + (2.0 / 3.0) * ue * dlnrho
    dup = (1.0 - qe) * qm - coup + (2.0 / 3.0) * up * dlnrho
    return [dv, ds, due, dup, lam]


def energy_per_mass(y) -> float:
    """Bernoulli constant: kinetic + enthalpy (5/3 u) + Poynting (s/v) + radiated so far."""
    v, s, ue, up, er = y
    return 0.5 * v**2 + (5.0 / 3.0) * (ue + up) + s / v + er


def integrate(w: Wind, r_end: float, rtol: float = 1e-10):
    y0 = [w.v0, w.sigma0 * w.v0**3, _u(T_LAUNCH), _u(T_LAUNCH), 0.0]
    def f(x, y):
        r = exp(x)
        return [r * d for d in terms(r, y, w)]
    sol = solve_ivp(f, (log(w.r0), log(r_end)), y0, method="Radau", rtol=rtol, atol=[1.0, 1.0, 1e6, 1e6, 1e6],
                    dense_output=True)
    if not sol.success:
        raise RuntimeError(sol.message)
    return sol


def state_at(w: Wind, r: float, sol=None):
    sol = integrate(w, r) if sol is None else sol
    v, s, ue, up, er = sol.sol(log(r))
    e0 = energy_per_mass([w.v0, w.sigma0 * w.v0**3, _u(T_LAUNCH), _u(T_LAUNCH), 0.0])
    va2 = s / v
    return {
        "v_over_c": v / wc.C,
        "v_over_v0": v / w.v0,
        "kinetic_share": 0.5 * v**2 / e0,
        "heat_share": (5.0 / 3.0) * (ue + up) / e0,
        "proton_heat_share": (5.0 / 3.0) * up / e0,
        "poynting_share": va2 / e0,
        "radiated_share": er / e0,
        "sigma_w": va2 / v**2,
        "mach": v / sqrt((10.0 / 9.0) * (ue + up)),
        "t_p": _t(up),
        "t_e": _t(ue),
    }


def half_time_launch_mass(lum, r, v_s, v_in, v0, boost=1.0):
    """WC2's half-life of T_e + T_p, with the shocked density set by the launch mass flux (Mdot = L/(v0 c))."""
    n_p = wc.n_shocked(lum, r, v_s, v_in) * (v_in / v0)
    u_ph = wc.u_photon(lum, r)
    tp0 = 2.0 * wc.t_shock(v_in)
    h0 = (1.0 + wc.M_E / wc.M_P) * tp0
    ev = lambda t, y, *a: y[0] + y[1] - 0.5 * h0  # noqa: E731
    ev.terminal = True
    t_end = 50.0 * wc.t_cool_two_temp(lum, r, v_s, v_in) * (v0 / v_in)
    sol = solve_ivp(cp.rhs, (0.0, t_end), [wc.M_E / wc.M_P * tp0, tp0], args=(n_p, u_ph, boost),
                    method="LSODA", rtol=1e-9, atol=1.0, events=ev)
    return float(sol.t_events[0][0])


def burn_radius_v(sigma: float, v_in: float, v0: float, boost: float = 1.0) -> float:
    """WC2's R_C (exact R^2 scaling) for a wind arriving at v_in with launch speed v0; v_s = sigma as in WC2."""
    lum = wc.luminosity(wc.m_sigma(sigma))
    r = wc.PC
    return r**2 / (sigma * half_time_launch_mass(lum, r, sigma, v_in, v0, boost))


@dataclass
class Numbers:
    v_over_c_at_r_h: float
    kinetic_share_at_r_h: float
    proton_heat_share_at_r_h: float
    heat_share_at_r_h: float
    poynting_share_at_r_h: float
    radiated_share: float
    sigma_w_at_r_h: float
    mach_at_r_h: float
    peak_proton_heat_share: float
    r_peak_pc: float
    heated_share_at_shock: float
    beta_after_shock: float
    turb_burned_after_shock: float
    burn_radius_pc_v0: float
    burn_radius_pc_heated: float
    burn_radius_pc_heated_fgq_density: float


def report(sigma_kms: float = 200.0) -> Numbers:
    w = make_wind(sigma_kms)
    s = sigma_kms * wc.KM
    rh = wc.r_influence(wc.m_sigma(s), s)
    sol = integrate(w, rh)
    st = state_at(w, rh, sol)
    # where the proton heat peaks
    xs = [log(w.r0) + i * (log(rh) - log(w.r0)) / 400 for i in range(401)]
    e0 = energy_per_mass(sol.sol(xs[0]))
    ph = [(5.0 / 3.0) * sol.sol(x)[3] / e0 for x in xs]
    k = max(range(len(ph)), key=ph.__getitem__)
    x, _, beta, heated = wm.post_shock(st["sigma_w"])
    v_in = st["v_over_c"] * wc.C
    return Numbers(st["v_over_c"], st["kinetic_share"], st["proton_heat_share"], st["heat_share"],
                   st["poynting_share"], st["radiated_share"], st["sigma_w"], st["mach"], ph[k],
                   exp(xs[k]) / wc.PC, heated, beta, cp.burned_share(beta),
                   burn_radius_v(s, w.v0, w.v0) / wc.PC, burn_radius_v(s, v_in, w.v0) / wc.PC,
                   cp.burn_radius(s, eta=v_in / wc.C) / wc.PC)


if __name__ == "__main__":
    print(report())
