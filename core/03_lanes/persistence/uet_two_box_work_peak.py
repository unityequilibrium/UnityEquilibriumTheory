"""Wave WP1 (topic 0.10): does the openness ceiling (D13) give the work peak of the two-box climate model?

Question
    The field's two-box climate model (Paltridge 1975; Lorenz et al. 2001, GRL 28, 415; Gordon and Zarmi
    1989, Am. J. Phys. 57, 995, the atmosphere as a solar-driven heat engine) has a warm box and a cold box,
    each heated by the Sun and cooling by radiation, joined by a heat transport F. The atmosphere is read as
    a heat engine with work W(F) = F (1 - T1/T0). The field also computes the MaxEP point, where the entropy
    made by the transport S(F) = F (1/T1 - 1/T0) is largest. Does UET's openness ceiling (claim
    C_L3_OPENNESS_ORDER, wave D13: P_max = K (sqrt T_h - sqrt T_c)^2) reproduce the work peak, how does
    sigma T^4 radiation move it, and how far is the work peak from the MaxEP point?

Field answer (B1): yes, the field has this. Gordon and Zarmi 1989 already treat the atmosphere as an
endoreversible engine and get the Curzon-Ahlborn form; Lorenz et al. 2001 compare the work peak and MaxEP.
This wave shows that UET's ceiling reproduces it and records the size of the differences. Not UET-distinct.

Model [field, linear radiation R(T) = A + B T]
    Energy balance: I0 - R(T0) - F = 0 (warm box), I1 - R(T1) + F_in_cold = 0 (cold box).
    With T0* = (I0 - A)/B and T1* = (I1 - A)/B ("reservoir" temperatures: the box temperatures with no
    transport), T0 = T0* - F/B. The field's model passes the whole F into the cold box (the work is
    dissipated as friction inside the atmosphere, and that heat ends up in the cold box): T1 = T1* + F/B.

[AI derivation] steps
    1. Work peak (field bookkeeping, x = F/B, a = T0*, c = T1*):
       W = B x (a - c - 2x)/(a - x); dW/dx = 0 gives 2x^2 - 4 a x + a (a - c) = 0, so
       x_W = a - sqrt(a (a + c)/2) and T0 = sqrt(a (a + c)/2), T1 = a + c - T0.
    2. MaxEP point: S = B x (a - c - 2x)/((a - x)(c + x)); dS/dx = 0 gives
       x_S = sqrt(a c) (sqrt a - sqrt c)/(sqrt a + sqrt c).
    3. Identity W = T1 S. Since T1 rises with F, at the MaxEP point dW/dF = S/B > 0, so the work peak
       always lies at larger transport than the MaxEP point (x_W > x_S).
    4. Mapping to D13 [AI_FROM_FIELD]: hot reservoir T_h = T0*, cold reservoir T_c = T1*, conductances
       g_h = g_c = B (radiation to space is each box's link to its reservoir), so K = B/2. D13 is the same
       circuit with the work taken out of the system: the cold box gets F - W, not F. A dissipated fraction
       e in [0, 1] covers both: T1 = T1* + (F - (1 - e) W)/B with W = F (1 - T1/T0), solved in closed form
       T1 = (T1* + e F/B)/(1 - (1 - e) F/(B T0)). e = 0 is D13 exactly; e = 1 is the field's model.
    5. Small temperature difference (D = a - c << a): both peaks sit at x = D/4 and both equal
       B D^2/(8 T) = (B/2) D^2/(4 T), which is D13's near-equal-temperature limit. The differences are of
       order D/T (the Carnot efficiency).
    6. sigma T^4 radiation (field model, e = 1): T0 = ((I0 - F)/sigma)^(1/4), T1 = ((I1 + F)/sigma)^(1/4).
       Compared with D13 using conductances linearised at each reservoir, g = 4 sigma T*^3 [AI choice of
       comparison, the small-flux limit].

What the action does NOT fix: I0, I1, A, B or the emissivity; which share of the work is dissipated in the
cold box (e); whether the real atmosphere sits at the work peak, at the MaxEP point or elsewhere (the field
dispute, see topics/0.10_Fluid_Dynamics_Chaos/Doc/LITERATURE_MAP_MAXEP_2026-12-03.md). No Earth numbers are
used; the input ratios in the tests are AI choices for illustration.
"""

from __future__ import annotations

import importlib
from math import sqrt

from scipy.optimize import minimize_scalar

d13 = importlib.import_module("docs.core.03_lanes.persistence.uet_openness_order")


# ---------------------------------------------------------------- linear radiation, general bookkeeping
def box_temperatures(F: float, T0s: float, T1s: float, B: float, e: float = 1.0) -> tuple[float, float]:
    """Warm and cold box temperatures for transport F; e is the share of the work dissipated in the cold box."""
    T0 = T0s - F / B
    T1 = (T1s + e * F / B) / (1.0 - (1.0 - e) * F / (B * T0))
    return T0, T1


def work(F: float, T0s: float, T1s: float, B: float, e: float = 1.0) -> float:
    T0, T1 = box_temperatures(F, T0s, T1s, B, e)
    return F * (1.0 - T1 / T0)


def entropy_production(F: float, T0s: float, T1s: float, B: float, e: float = 1.0) -> float:
    T0, T1 = box_temperatures(F, T0s, T1s, B, e)
    return F * (1.0 / T1 - 1.0 / T0)


def _argmax(fun, hi: float) -> float:
    r = minimize_scalar(lambda F: -fun(F), bounds=(0.0, hi), method="bounded", options={"xatol": 1e-14 * hi})
    w = 0.02 * hi
    lo2, hi2 = max(0.0, r.x - w), min(hi, r.x + w)
    r = minimize_scalar(lambda F: -fun(F), bounds=(lo2, hi2), method="bounded", options={"xatol": 1e-15 * hi})
    return float(r.x)


def work_peak_numeric(T0s: float, T1s: float, B: float, e: float = 1.0) -> tuple[float, float]:
    """(F at the work peak, W there), found numerically over F."""
    hi = B * (T0s - T1s) / 2.0  # transport at which T1 = T0, for every e
    F = _argmax(lambda F: work(F, T0s, T1s, B, e), hi)
    return F, work(F, T0s, T1s, B, e)


def maxep_numeric(T0s: float, T1s: float, B: float) -> tuple[float, float]:
    hi = B * (T0s - T1s) / 2.0
    F = _argmax(lambda F: entropy_production(F, T0s, T1s, B), hi)
    return F, entropy_production(F, T0s, T1s, B)


def work_peak_closed_form(T0s: float, T1s: float, B: float) -> tuple[float, float]:
    """Field bookkeeping (e = 1): x_W = a - sqrt(a (a + c)/2)."""
    a, c = T0s, T1s
    T0 = sqrt(a * (a + c) / 2.0)
    F = B * (a - T0)
    return F, F * (1.0 - (a + c - T0) / T0)


def maxep_closed_form(T0s: float, T1s: float, B: float) -> float:
    a, c = T0s, T1s
    return B * sqrt(a * c) * (sqrt(a) - sqrt(c)) / (sqrt(a) + sqrt(c))


def d13_ceiling(T0s: float, T1s: float, B: float) -> float:
    """UET openness ceiling with T_h = T0*, T_c = T1*, g_h = g_c = B."""
    return d13.max_power_closed_form(T0s, T1s, B, B)


# ---------------------------------------------------------------- sigma T^4 radiation (field model, e = 1)
def radiative_temperatures(F: float, I0: float, I1: float, sigma: float = 1.0) -> tuple[float, float]:
    return ((I0 - F) / sigma) ** 0.25, ((I1 + F) / sigma) ** 0.25


def radiative_work(F: float, I0: float, I1: float, sigma: float = 1.0) -> float:
    T0, T1 = radiative_temperatures(F, I0, I1, sigma)
    return F * (1.0 - T1 / T0)


def radiative_entropy(F: float, I0: float, I1: float, sigma: float = 1.0) -> float:
    T0, T1 = radiative_temperatures(F, I0, I1, sigma)
    return F * (1.0 / T1 - 1.0 / T0)


def radiative_peaks(I0: float, I1: float, sigma: float = 1.0) -> dict[str, float]:
    hi = (I0 - I1) / 2.0
    F_W = _argmax(lambda F: radiative_work(F, I0, I1, sigma), hi)
    F_S = _argmax(lambda F: radiative_entropy(F, I0, I1, sigma), hi)
    T0s, T1s = (I0 / sigma) ** 0.25, (I1 / sigma) ** 0.25
    ceiling = d13.max_power_closed_form(T0s, T1s, 4 * sigma * T0s**3, 4 * sigma * T1s**3)
    return {
        "F_work_peak": F_W,
        "W_peak": radiative_work(F_W, I0, I1, sigma),
        "F_maxep": F_S,
        "W_at_maxep": radiative_work(F_S, I0, I1, sigma),
        "d13_ceiling_linearised": ceiling,
    }
