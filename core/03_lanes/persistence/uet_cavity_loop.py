"""Wave CV1 (topic 0.2): the hole "scrapes space" - the cavity as a store in the hole-cluster loop.

Question (author 2026-12-07: "หลุมดำขูด space" read as "แบบ ก ขุดโพรง" - the author chose this reading among three AI
readings - then "คำนวณเลย"). HL1 wrote the jet as heat into the hot store; LD1 left the delay and the lifted share eps
open. In the author's picture the hole spends its own gas and spin to carve cavities so the gas around it does not
all cool at once. This wave puts the cavity into the loop as a store and asks what it fixes: the delay, the lifted
share, and whether a steady floor at t_cool/t_ff = 10 follows.
Field: buoyant radio cavities heat cluster cores and drag low-entropy gas up behind them (Churazov et al. 2001;
Birzan et al. 2004; McNamara & Nulsen 2007; McNamara et al. 2016 [recall]); rise speed about half the sound speed
[recall]. Not UET-distinct. Mapping (cavity = store between hole and hot gas): AI, from the field.

Model [AI derivation; AI choices marked]. Potential with flat rotation (g = v_K^2 / r, the SC1 q = 1 atmosphere),
t_ff = sqrt(2 r / g) = sqrt(2) r / v_K, times in t_ff at the launch radius, taken equal to the release radius of LD1.
1. Cavity store (OS1 flow): dE/dt = P_jet - E / t_rise; a first-order delay of mean t_rise that loses no energy.
2. Rise at beta v_K (AI choice, beta = 0.3-0.8) from r to lam r (lam = 1.5-3): t_rise = (lam - 1) / (sqrt(2) beta).
3. Condensed gas falls back from rest: t_fall = sqrt(pi) / 2 = 0.886 t_ff (free fall; 2-4 t_ff with drag, scanned).
   Loop delay tau = (t_rise + t_fall) / x in t_cool: it shrinks as the pinned x rises.
4. Lifted share: cavity enthalpy gamma/(gamma-1) p V replaces the cooling enthalpy 5/2 kT per particle, so the mass
   displaced per mass that cools is 2.5 (gamma - 1) / gamma = 5/8 for gamma = 4/3 (1 for 5/3), independent of
   density and temperature. eps = eta 5/8 with eta = lifted / displaced mass (AI choice, 0.1-1).
5. Reach: a cavity rising by lam cannot lift gas by more than lam, so the lift U(x_s) at the pinned tail needs
   U(x_s) <= lam.
Results [checked in core/05_tests/physics/test_cavity_loop.py]
6. Delay at x = 10: 0.13-0.56 t_cool (lam = 1.5-3, beta = 0.3-0.8, free fall; 0.54 for lam = 2, beta = 0.5 and a
   fall of 4 t_ff); 0.23 for lam = 2, beta = 0.5, free fall: inside LD1's steady range.
7. eps = 0.06-0.63, so f / eps = 4e-3 to 4e-2 at CF1's f = 2.6e-3.
8. Floor 10 with the cavity's own delay and share (sphere drag 50 pc, lam = 2, beta = 0.5, free fall): log-normal
   lift spread at least 0.20-0.28 wide in ln u (eta = 0.1-1), median lift at most 1.6-1.1; with a fall of 4 t_ff:
   0.46-0.64 and 1.0-0.42.
9. Because the delay in t_cool falls as x_s rises, UP1-sized lifts (median 1.2-3, width >= 0.3, sphere drag 50 pc,
   lam = 2, beta = 0.5) pin x_s = 12-91 and are all steady; width 0.2 (x_s = 9-21) cycles. Without drag or with axial
   drag only, the same lifts pin x_s = 2-50 and are steady only for width >= 0.5 (0.7 at median 1.2, no drag).
10. Reach: the pinned tail at x_s = 10 needs a lift of 2.2 (sphere drag 50 pc), 5.8 (axial drag) or 8.6 (no drag).
   Cavities rising by lam = 1.5-3 give 2.2 only if lam >= 2.25 and the gas is strongly coupled; with axial or no drag
   the cavity cannot carry gas high enough. This agrees with FD1 (slow filaments need strong coupling).
   Inference (not computed against data): carving cavities sets the loop's delay near 0.2-0.3 t_cool and its lifted
   share up to ~0.6, which makes a steady floor near 10-20 possible if lifted gas is strongly coupled to the hot gas
   and cavities rise to at least ~2.2 times their launch radius. The hole's spending (the author's "sacrifice") then
   both heats the gas and sets which part of it condenses: one act closes both ends of the loop.
Numbers: topics/0.2_Black_Hole_Physics/Result/cv1_cavity_loop_2026-12-07.json (script
core/03_lanes/persistence/cv1_cavity_loop_scan.py; R_crit(u) read from the committed LD1 output).

Where it fails: one cavity at a time, no sound waves or shocks (the share of jet energy each carries is not computed);
launch and release radius taken equal; rise at a fixed fraction of v_K; eta and the lift spread are not derived from
the wake; LD1's and HL1's limits. "Survival" is not defined here: feedback that stops cooling also stops star
formation (STRESS_10), so this wave says nothing yet on whether the hole helps its neighbours survive.
"""

from __future__ import annotations

from math import exp, pi, sqrt

import numpy as np

import uet_hole_loop as hl
import uet_lift_spread as ls
import uet_one_store as os1

FALL_FREE = sqrt(pi) / 2.0  # free fall from rest to the centre in a flat-rotation-curve potential, in t_ff at the start


def rise_time(lam, beta):
    """Time for a cavity rising at beta v_K (v_K constant, g = v_K^2 / r) from r to lam r, in t_ff at r."""
    return (lam - 1.0) / (sqrt(2.0) * beta)


def displaced_share(gamma_b=4.0 / 3.0):
    """Mass the cavities displace per mass that cools, when their enthalpy replaces the cooling enthalpy (5/2 kT)."""
    return 2.5 * (gamma_b - 1.0) / gamma_b


def lifted_share(eta, gamma_b=4.0 / 3.0):
    """eps of LD1: lifted mass per cooling mass, with eta = lifted / displaced mass."""
    return eta * displaced_share(gamma_b)


def loop_delay(x, lam, beta, t_fall=FALL_FREE):
    """Feedback delay in t_cool at t_cool/t_ff = x: cavity rise plus fall of the condensed gas."""
    return (rise_time(lam, beta) + t_fall) / x


def cavity_rhs(t, y, power, t_rise):
    """Cavity energy as a store (OS1 flow): inflow = jet power, burn = enthalpy handed to the hot gas over the rise."""
    return os1.flow(np.asarray(y, float), 0.0, lambda F: 0 * F, lambda F: F / t_rise, inflow=power(t))


def floor_case(f, curve, x=10.0, lam=2.0, beta=0.5, t_fall=FALL_FREE, eta=1.0, gamma_b=4.0 / 3.0, **kw):
    """Narrowest log-normal lift spread that pins t_cool/t_ff = x and stays steady with the cavity's own delay and
    lifted share; also whether the cavity reaches high enough to give the lift the pinned tail needs."""
    eps = lifted_share(eta, gamma_b)
    tau = loop_delay(x, lam, beta, t_fall)
    if f >= eps:
        return {"eps": eps, "tau_tcool": tau, "possible": "no"}
    w, med = ls.lognormal_for(x, f, curve, tau, eps, **kw)
    u_need = exp(curve.ln_lift(x))
    return {"eps": eps, "tau_tcool": tau, "possible": "yes", "min_width": w, "max_median": med,
            "lift_needed": u_need, "reach_ok": "yes" if u_need <= lam else "no"}


def steady(e, tau, t_e=5.0 / 3.0, t_c=0.1, k=40):
    """Is the loop steady with switch steepness e at delay tau (t_cool)?"""
    return hl.growth(hl.A_COOL * e, t_e, t_c, tau, k)[0] < 0.0


def lowest_steady_floor(f, curve, m, w, lam, beta, t_fall=FALL_FREE, eta=1.0):
    """For a log-normal spread (median m, width w): pinned x_s from LD1 and whether the cavity's delay at x_s
    keeps it steady."""
    eps = lifted_share(eta)
    xs, e = ls.pinned(f, curve, "lognormal", m, w, eps)
    return xs, e, steady(e, loop_delay(xs, lam, beta, t_fall))
