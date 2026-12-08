"""Wave FD1 (topic 0.2): what drag does a radial filament feel falling along its own axis, and what lift does it need?

Question (author 2026-12-07: "แรงต้านของเส้นใย", then "คำนวณเลย"; the question is an AI choice following UP1).
UP1 found that lifted gas condenses at t_cool/t_ff = 10 after a lift of 1.4-2.2 in radius if it feels sphere drag
(C = 0.75) and 8.6 without drag. A radial filament falls along its axis: only its end pushes gas aside, its sides
shear past the hot gas, and in magnetised plasma viscosity acts mainly along field lines (Braginskii [recall]).
Field: turbulent skin friction C_f ~ 0.005-0.01 for flat plates and axial cylinders (laboratory [recall]); Spitzer ion
viscosity eta = 5500 (T / 1e8 K)^(5/2) g/cm/s at ln Lambda = 40 (Sarazin 1988 [recall]); observed Halpha and
molecular filament speeds ~100 km/s, well below free fall (Fabian et al. 2003; Russell et al. 2016-2019 [recall]).
Not UET-distinct. Mapping: AI, as UP1.

Model [AI derivation; AI choices marked]: the UP1 parcel (lift factor u, 1 + delta0 = u^(3 alpha_K / 5), released at
rest, no geometric compression, full buoyancy) as a cylinder of radius a and length L = A a (aspect A fixed as it
shrinks, AI choice; a follows SC1's mass conservation). Mass pi a^2 L rho (1 + delta).
1. End-cap pressure drag C_end (1/2) rho v^2 pi a^2: dv/dt = -C_end v^2 / (2 A a (1 + delta)), i.e. SC1's sphere drag
   3 C v^2 / (8 a (1 + delta)) with C_eq = 4 C_end / (3 A).
2. Turbulent side friction C_f (1/2) rho v^2 2 pi a L: dv/dt = -C_f v^2 / (a (1 + delta)), C_eq = 8 C_f / 3.
3. Laminar viscous shear across a layer of thickness a, stress rho nu v / a on the sides: dv/dt = -2 nu v /
   (a^2 (1 + delta)), with nu = eta / rho, eta at fixed T and rho ~ r^-p, so nu ~ r^p (upper bound: isotropic
   viscosity; with the field along the filament perpendicular viscosity is ~0). Terminal speed
   v_t = g delta a^2 / (2 nu) when it dominates.
Velocities in physical units: r0 / t_ff = sqrt(p k T / (2 mu m_p)), independent of r0.
Results [AI derivation; checked in core/05_tests/physics/test_filament_drag.py], kT = 4 keV, r0 = 10 kpc,
a0 = 5e-3 r0, velocity unit 730 km/s:
4. Axial drag is weak: C_eq = 0.0067 (end cap, A = 200) to 0.067 (A = 20); side friction 0.013-0.027; together at
   most 0.093, i.e. 8-110 times below the sphere's 0.75. Lift for t_cool/t_ff = 10: 8.4, 6.5, 8.2 and 5.8 for these
   cases (sphere 2.2, none 8.6). Isotropic Spitzer viscosity (nu = 6.5e-4 r0^2/t_ff) glues the filament to the hot
   gas: lift ~1.0 suffices; at 1e-1 and 1e-2 of Spitzer, 7.3 and 8.5.
5. Speeds: after a lift of 2 at t_cool/t_ff = 10 the peak infall speed is 595 km/s without drag, 265-520 km/s with
   axial drag, 105 km/s with sphere drag and 205 km/s with full viscosity; at the lifts weak axial drag needs for 10,
   1100-2100 km/s.
   Inference (not computed against data): observed filament speeds ~100 km/s need coupling as strong as sphere drag or
   unsuppressed viscosity (or magnetic support), and that same coupling makes lifts of ~1-2 enough. Weak axial drag
   would mean both large lifts and fast infall. Slow speeds and small lifts go together.
Numbers: topics/0.2_Black_Hole_Physics/Result/fd1_filament_drag_2026-12-07.json (script
core/03_lanes/persistence/fd1_filament_drag_scan.py).

Where it fails: one parcel released at rest; fixed aspect ratio; laboratory skin friction carried into magnetised
plasma; the viscous layer thickness a is an order-of-magnitude choice; no magnetic tension or support; SC1 criteria.
"""

from __future__ import annotations

from math import exp, expm1, log, sqrt

from scipy.integrate import solve_ivp
from scipy.optimize import brentq

import uet_sheet_conduction as fc
import uet_spherical_compression as sc
import uet_uplift as up

ETA0 = 5500.0  # g/cm/s at 1e8 K, ln Lambda = 40


def c_eq_end(c_end: float, aspect: float) -> float:
    """Result 1."""
    return 4.0 * c_end / (3.0 * aspect)


def c_eq_skin(c_f: float) -> float:
    """Result 2."""
    return 8.0 * c_f / 3.0


def velocity_unit_kms(kt_kev: float, p: float = fc.P_SLOPE) -> float:
    """r0 / t_ff in km/s."""
    return sqrt(p * kt_kev * fc.KEV / (2.0 * fc.MU * fc.M_P)) / 1e5


def nu_code(kt_kev: float, r0_kpc: float, R0: float, suppression: float = 1.0) -> float:
    """Spitzer kinematic viscosity at r0 in units of r0^2 / t_ff, for t_cool/t_ff = R0 there."""
    r = r0_kpc * fc.KPC
    n = fc.density_for_ratio(R0, r, kt_kev)
    eta = suppression * ETA0 * (kt_kev * fc.KEV / fc.K_B / 1e8) ** 2.5
    return eta / (fc.MU * fc.M_P * n) * fc.free_fall_time(r, kt_kev) / r**2


def rhs(t, y, R0, c_eq, nu0, a0, d0, q=1.0, alpha_k=sc.ALPHA_K):
    r, v, s = y
    tau, p = sc.profile(q, alpha_k)
    g = 2.0 * r ** (-q)
    d = exp(-0.6 * s)
    a = a0 * (d0 / d) ** (1.0 / 3.0) * r ** (p / 3.0)
    acc = -g * expm1(-0.6 * s) / d
    acc -= (3.0 * c_eq / (8.0 * a)) * v * abs(v) / d  # Results 1-2
    acc -= 2.0 * nu0 * r**p * v / (a * a * d)  # Result 3
    net = expm1(-0.6 * sc.H * s) - expm1(-0.6 * (2.0 - sc.ALPHA) * s)
    return [v, acc, net / (R0 * r ** (0.5 * tau + p)) - alpha_k * v / r]


def evolve(R0, u, c_eq=0.0, nu0=0.0, a0=sc.A0, r_end=sc.R_END, t_end=sc.T_END):
    d0 = 1.0 + up.contrast_from_lift(u)
    s0 = -(5.0 / 3.0) * log(d0)
    ev_c = lambda t, y, *a: y[2] + (5.0 / 3.0) * log(sc.D_COND)  # noqa: E731
    ev_c.terminal, ev_c.direction = True, -1
    ev_r = lambda t, y, *a: y[0] - r_end  # noqa: E731
    ev_r.terminal, ev_r.direction = True, -1
    ev_b = lambda t, y, *a: y[2]  # noqa: E731
    ev_b.terminal, ev_b.direction = True, 1
    sol = solve_ivp(rhs, (0.0, t_end), [1.0, 0.0, s0], args=(R0, c_eq, nu0, a0, d0), method="LSODA", rtol=1e-9,
                    atol=1e-13, events=(ev_c, ev_r, ev_b))
    for k, name in enumerate(("condensed", "reached_centre", "lost_contrast")):
        if sol.t_events[k].size:
            return name, sol
    return "timeout", sol


def critical_ratio(u, c_eq=0.0, nu0=0.0, a0=sc.A0, lo=1e-2, hi=1e4, n_iter=25):
    ok = lambda lr: evolve(exp(lr), u, c_eq, nu0, a0)[0] == "condensed"  # noqa: E731
    a, b = log(lo), log(hi)
    if not ok(a):
        return None
    if ok(b):
        return hi
    for _ in range(n_iter):
        m = 0.5 * (a + b)
        a, b = (m, b) if ok(m) else (a, m)
    return exp(0.5 * (a + b))


def lift_for_ratio(target=10.0, c_eq=0.0, nu0=0.0, a0=sc.A0):
    g = lambda lu: log(critical_ratio(exp(lu), c_eq, nu0, a0, n_iter=20) or 1e-2) - log(target)  # noqa: E731
    if g(log(1.0001)) >= 0.0:
        return 1.0
    return exp(brentq(g, log(1.0001), log(100.0), xtol=2e-3))


def peak_speed(R0, u, c_eq=0.0, nu0=0.0, a0=sc.A0):
    """Largest infall speed (units of r0 / t_ff) before the outcome, and the outcome."""
    out, sol = evolve(R0, u, c_eq, nu0, a0)
    return float(abs(sol.y[1]).max()), out
