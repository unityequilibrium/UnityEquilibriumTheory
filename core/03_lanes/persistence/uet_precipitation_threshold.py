"""Wave PT1 (topic 0.2): why does cluster gas regulate itself near t_cool/t_ff ~ 10, and what does one blob need to condense?

Question (author 2026-12-07: "Why t_cool/t_ff ~ 10", then "คำนวณเลย"; the question is open item 3 of
topics/0.2_Black_Hole_Physics/Doc/LITERATURE_MAP_BH_JETS_2026-12-07.md). JF1 found that hot gas cannot pay most jets,
so the hole lives on cold rain or on its spin store. This wave asks when hot gas turns into rain: the switch between
the store (hot gas held up by pressure) and the income (cold gas falling in).

Field (read 2026-12-07): the blob model of Pizzolato & Soker 2005 as rewritten by Singh & Sharma 2015 (1409.1220,
eqs. 15-18, 21 [full text]): a blob in pressure balance, buoyancy and drag C v^2 3/(8a), heating equal to the mean
cooling, t_TI = gamma t_cool / (1 - dlnLambda/dlnT) = (10/9) t_cool for heating per volume. They find runaway from tiny
amplitude only for t_cool/t_ff <~ 1 in a plane-parallel atmosphere and <~ 10 with spherical compression (one
mixing-length-like parameter); above that a finite over-density is needed (numerical, their figs. 6-7). Plane-parallel
simulations give ~1 (McCourt et al. 2012, 1105.2563 [abstract]); spherical simulations ~10 (Sharma et al. 2012,
1106.4816 [abstract]); larger perturbations condense at higher ratios (Choudhury, Sharma, Quataert 2019, 1901.02903
[abstract]); magnetic tension suppresses the buoyant oscillation (Ji, Oh, McCourt 2018, 1710.00822 [abstract]);
turbulence can drive the oscillation into condensation for 10-20 (Voit 2018, 1803.06036 [abstract]). The field has the
model; this wave reproduces the plane-parallel blob and adds a closed form for the drag-limited threshold.
Not UET-distinct. Mapping (hot gas = store, condensed rain = income for the hole): AI, from the field.

Model [same equations as Singh & Sharma 2015, plane-parallel, local background; units r = 1, t_ff = sqrt(2r/g) = 1,
so g = 2]. sigma = ln(K_blob / K_ambient), D = 1 + delta = exp(-3 sigma / 5) at equal pressure, R = t_cool / t_ff,
alpha = dlnLambda/dlnT (1/2 free-free), heating ~ rho^h (h = 0 per volume, the field's choice; h = 1 per mass),
ambient entropy K ~ r^alpha_K (alpha_K = 1.1, cluster profiles [recall]), a = blob radius / r, C = drag coefficient:
    dx/dt = v,   dv/dt = -g delta/D - sign(v) (3C / 8a) v^2 / D,
    dsigma/dt = (D^h - D^(2 - alpha)) / R - alpha_K v,   a^3 D fixed (mass).

Results [AI derivation; checked in core/05_tests/physics/test_precipitation_threshold.py]
1. Linear: s^2 - s / t_TI + N^2 = 0 with t_TI = 5R / (3 (2 - alpha - h)) (= 10R/9 for h = 0) and N^2 = 6 alpha_K / 5
   (N t_ff = 1.149). Gravity never stabilises: for t_TI > 1/(2N) the blob oscillates and grows at 1/(2 t_TI); it grows
   without oscillating only for R < 0.39 (h = 0). So linear theory has no threshold near 10.
2. Drag-limited blob (terminal speed v_t^2 = 16 a |sigma| / (5 C), small |sigma|): the contrast grows only if
       R < R_crit = (3 (2 - alpha - h) / (5 alpha_K)) sqrt(5 C |sigma0| / (16 a)),
   so R_crit grows as sqrt(delta0 r / a). Checked against the full equations as sigma0 -> 0.
3. Numbers (h = 0, C = 0.75 as in the field, alpha_K = 1.1; full equations):
   - no drag (criterion: condense before the first return to neutral buoyancy, an AI choice): R_crit = 0.72, 1.06,
     2.26 for delta0 = 0.1, 0.3, 1 (h = 1: 0.27, 0.44, 1.13). This is the field's plane-parallel ~1.
   - drag, a = 1e-3 r: R_crit = 5.3, 9.5, 19.8 (closed form 5.0, 8.3, 13.5; it holds to 6% at delta0 = 0.1).
   - blob radius that puts R_crit at 10: a = 2.8e-4, 9.1e-4, 4.0e-3 r, i.e. 2.8, 9 and 40 pc for a blob at 10 kpc
     (h = 1: about ten times smaller). So drag alone reaches the observed 10 only for pc to tens-of-pc blobs.

Where it fails: plane-parallel and local (no spherical compression, which is the field's route to 10), fixed
background, free-free cooling with alpha = 1/2 down to D = 10 (real cooling rises below 1e7 K, which only speeds the
runaway), no conduction, mixing, magnetic tension or turbulence; the "condensed" (D >= 10) and "damped" (first return to
sigma = 0) criteria are AI choices; C, alpha_K, h are field or AI values. Whether a pc-size blob survives conduction is
not computed here.
"""

from __future__ import annotations

from math import exp, expm1, log, sqrt

import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

G = 2.0  # g in units r / t_ff^2 with t_ff = sqrt(2 r / g)
D_COND = 10.0


def t_ti(R: float, alpha: float = 0.5, h: float = 0.0) -> float:
    return 5.0 * R / (3.0 * (2.0 - alpha - h))


def n2(alpha_k: float = 1.1) -> float:
    return 0.6 * G * alpha_k


def linear_roots(R: float, alpha: float = 0.5, h: float = 0.0, alpha_k: float = 1.1) -> np.ndarray:
    """Result 1: roots s of s^2 - s / t_TI + N^2 = 0 (units 1/t_ff)."""
    return np.roots([1.0, -1.0 / t_ti(R, alpha, h), n2(alpha_k)])


def rhs(t, y, R, alpha, h, alpha_k, c_drag, a0, d0):
    x, v, s = y
    d = exp(-0.6 * s)
    acc = -G * expm1(-0.6 * s) / d  # expm1 keeps delta exact for tiny contrasts
    if c_drag > 0.0:
        a = a0 * (d0 / d) ** (1.0 / 3.0)
        acc -= np.sign(v) * 3.0 * c_drag / (8.0 * a) * v * v / d
    net = expm1(-0.6 * h * s) - expm1(-0.6 * (2.0 - alpha) * s)  # D^h - D^(2 - alpha)
    return [v, acc, net / R - alpha_k * v]


def evolve(R, delta0, a0=0.0, c_drag=0.0, alpha=0.5, h=0.0, alpha_k=1.1, t_max=None):
    """Integrate a blob released at rest with over-density delta0. Returns 'condensed' or 'damped'."""
    s0 = -(5.0 / 3.0) * log(1.0 + delta0)
    cond = lambda t, y, *p: y[2] + (5.0 / 3.0) * log(D_COND)
    cond.terminal, cond.direction = True, -1
    damp = lambda t, y, *p: y[2]
    damp.terminal, damp.direction = True, 1
    t_end = t_max if t_max is not None else 200.0 * max(1.0, t_ti(R, alpha, h))
    sol = solve_ivp(rhs, (0.0, t_end), [0.0, 0.0, s0], args=(R, alpha, h, alpha_k, c_drag, a0, 1.0 + delta0),
                    method="LSODA", rtol=1e-10, atol=1e-14, events=(cond, damp))
    if sol.t_events[0].size:
        return "condensed"
    return "damped"


def critical_ratio(delta0, a0=0.0, c_drag=0.0, alpha=0.5, h=0.0, alpha_k=1.1, lo=1e-3, hi=1e4) -> float:
    """Largest R = t_cool/t_ff at which the blob still condenses (bisection in log R)."""
    f = lambda lr: 1.0 if evolve(exp(lr), delta0, a0, c_drag, alpha, h, alpha_k) == "condensed" else -1.0
    a, b = log(lo), log(hi)
    if f(a) < 0 or f(b) > 0:
        raise ValueError("threshold not bracketed")
    for _ in range(40):
        m = 0.5 * (a + b)
        if f(m) > 0:
            a = m
        else:
            b = m
    return exp(0.5 * (a + b))


def drag_threshold(delta0, a0, c_drag=0.75, alpha=0.5, h=0.0, alpha_k=1.1) -> float:
    """Result 2: closed form for small |sigma0| in the terminal-speed regime."""
    s0 = (5.0 / 3.0) * log(1.0 + delta0)
    return 3.0 * (2.0 - alpha - h) / (5.0 * alpha_k) * sqrt(5.0 * c_drag * s0 / (16.0 * a0))


def size_for_ratio(R, delta0, c_drag=0.75, alpha=0.5, h=0.0, alpha_k=1.1) -> float:
    """Blob radius (units r) that puts the closed-form threshold at R."""
    s0 = (5.0 / 3.0) * log(1.0 + delta0)
    k = 3.0 * (2.0 - alpha - h) / (5.0 * alpha_k)
    return 5.0 * c_drag * s0 / 16.0 * (k / R) ** 2


def size_for_ratio_full(R, delta0, c_drag=0.75, alpha=0.5, h=0.0, alpha_k=1.1) -> float:
    """Same from the full equations: the blob radius at which critical_ratio = R."""
    g = lambda la: log(critical_ratio(delta0, exp(la), c_drag, alpha, h, alpha_k)) - log(R)
    return exp(brentq(g, log(1e-7), log(0.5), xtol=1e-6))


def example() -> dict:
    out = {"no_drag": {}, "drag": {}, "size_for_10": {}}
    for d0 in (0.1, 0.3, 1.0):
        out["no_drag"][d0] = critical_ratio(d0)
        out["drag"][d0] = {a: (critical_ratio(d0, a, 0.75), drag_threshold(d0, a)) for a in (1e-4, 1e-3, 1e-2)}
        out["size_for_10"][d0] = (size_for_ratio_full(10.0, d0), size_for_ratio(10.0, d0))
    return out


if __name__ == "__main__":
    print(linear_roots(1.0), 0.9 / (2.0 * sqrt(n2())))
    import json
    print(json.dumps(example(), indent=1, default=str))
