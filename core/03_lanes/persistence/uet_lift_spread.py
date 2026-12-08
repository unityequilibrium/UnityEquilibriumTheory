"""Wave LD1 (topic 0.2): the condensation switch's steepness from the spread of uplift.

Question (author 2026-12-07: "หาความชันจากระยะยก", then "คำนวณเลย"; the question is an AI proposal following HL1).
HL1 left the steepness n of the condensation switch s(x) as a scanned form. If condensation comes from uplift (UP1,
FD1), different parcels are lifted by different factors u, and a parcel lifted by u condenses where t_cool/t_ff is
below R_crit(u). The switch is then the share of lifted gas whose lift is large enough: s(x) = eps Q(U(x)), with
Q the survival function of the lift spread, U = R_crit^-1 and eps the share of the cooling gas that is lifted at all.
Field: uplift-driven condensation and chaotic cold accretion (McNamara et al. 2016; Gaspari et al. 2013; Voit et al.
2017 [recall]); the spread of lift is not, as far as I recall, a quantity the field quotes. Not UET-distinct.
Mapping (hot store -> cold income through the lift spread): AI. The three spread families are AI choices.

Derivation [AI derivation; checked in core/05_tests/physics/test_lift_spread.py]
1. Steepness -d ln s / d ln x = h(ln U) / gamma(U): h the hazard of the spread in ln u, gamma = d ln R_crit / d ln u.
   HL1's loop gain is G = 0.9 times this at the steady state, and the linear loop depends on the switch only
   through G, so HL1's stability results carry over without a switch form.
2. Pinning: s(x_s) = f gives ln U(x_s) = Q^-1(f / eps): the steady t_cool/t_ff is set by the tail of the lift spread
   at the share f / eps, not by its median.
3. Families: log-normal in ln u (median m, width w): h = phi(z) / (w Q(z)), about 3.1 / w at f = 2.6e-3;
   log-logistic: exactly HL1's switch with x* = R_crit(m), n = 1 / (w gamma) when R_crit is a power law (second
   route, test); power-law tail Q = u^(-1/w): constant steepness 1 / (w gamma).
Results (R_crit(u) recomputed from UP1 and FD1 at u = 1.05-10, monotone cubic in log-log, straight beyond u = 10;
gamma 3-7 at u = 1.05 falling to 0.7-1.0 at u = 10; loop as HL1: t_E = 5/3, t_c = 0.1, 40 stages):
4. Largest steady steepness: 19.8, 7.2, 2.1 for delays 0.1, 0.3, 1 t_cool (G = 17.8, 6.5, 1.9).
5. Pinning at x_s = 10, sphere drag on a 50 pc blob, f = 2.6e-3: a log-normal spread must be at least w = 0.14,
   0.38, 1.3 wide in ln u (delay 0.1, 0.3, 1 t_cool), with median lift at most 1.5, 0.79, 0.06. If only a tenth of the
   cooling gas is lifted (eps = 0.1): w >= 0.10, 0.28, 0.98 and median <= 1.8, 1.3, 0.33. Without drag, delay 0.3:
   w >= 0.43, median <= 2.6. Other drag cases fall between (table in the output).
6. Lifts of the size UP1 found (median 1.2-3, w = 0.2-1, sphere drag, f = 2.6e-3, eps = 1) pin x_s = 9-100; at delay
   0.3 t_cool only w >= 0.7 is steady, and then x_s >= 30. A spread narrow enough to pin x_s ~ 10 is too steep to
   stay steady unless the delay is below ~0.1 t_cool.
7. Power-law tail: x_s = 10 needs an index 1/w = 7.3 (sphere drag, 50 pc), steepness 6.5, steady at delay 0.3 but
   not at 1; 2.8 and steepness 2.8 without drag.
   Inference (not computed against data): a steady floor at t_cool/t_ff ~ 10 needs lifts spread over at least a
   factor ~1.5 (w ~ 0.4) with most gas lifted little, and a delay of at most ~0.3 t_cool; with a delay of about one
   t_cool no lift spread gives a steady floor at 10 and the loop must cycle. This sharpens HL1's inference. The spread
   of lift factors of low-entropy gas (for example the radial extent of cold or metal-rich gas against bubble size,
   system by system) is the data shape a later Test Card would need.
Numbers: topics/0.2_Black_Hole_Physics/Result/ld1_lift_spread_2026-12-07.json (script
core/03_lanes/persistence/ld1_lift_spread_scan.py).

Where it fails: R_crit(u) is UP1's single parcel released at rest (FD1 drag); extrapolated as a straight log-log line
beyond u = 10 (x_s above ~34 with sphere drag); the spread families are forms, not derived; eps unknown (scanned);
every lifted parcel is treated alike apart from u; HL1's one-zone loop.
"""

from __future__ import annotations

from math import exp, log

import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.optimize import brentq
from scipy.stats import norm

import uet_hole_loop as hl

FAMILIES = ("lognormal", "loglogistic", "pareto")


class RCurve:
    """R_crit(u) through tabulated points: monotone cubic in (ln u, ln R), straight lines beyond the ends."""

    def __init__(self, lifts, ratios):
        self.y = np.log(np.asarray(lifts, float))
        self.r = np.log(np.asarray(ratios, float))
        if np.any(np.diff(self.y) <= 0) or np.any(np.diff(self.r) <= 0):
            raise ValueError("R_crit must rise with lift")
        self.p = PchipInterpolator(self.y, self.r)
        self.dp = self.p.derivative()
        self.s0, self.s1 = float(self.dp(self.y[0])), float(self.dp(self.y[-1]))

    def ln_r(self, y):
        if y < self.y[0]:
            return float(self.r[0] + self.s0 * (y - self.y[0]))
        if y > self.y[-1]:
            return float(self.r[-1] + self.s1 * (y - self.y[-1]))
        return float(self.p(y))

    def gamma(self, y):
        """d ln R_crit / d ln u."""
        if y < self.y[0]:
            return self.s0
        if y > self.y[-1]:
            return self.s1
        return float(self.dp(y))

    def ln_lift(self, x):
        """ln U(x): the lift whose threshold is x."""
        lx = log(x)
        return brentq(lambda y: self.ln_r(y) - lx, self.y[0] - 60.0, self.y[-1] + 60.0, xtol=1e-14, rtol=1e-15)


def log_survival(y, fam, m, w):
    """ln Q(y): log of the share of lifted gas with ln u > y."""
    if fam == "lognormal":
        return float(norm.logsf((y - log(m)) / w))
    if fam == "loglogistic":
        return float(-np.logaddexp(0.0, (y - log(m)) / w))
    if fam == "pareto":
        return -max(y, 0.0) / w
    raise ValueError(fam)


def hazard(y, fam, m, w):
    """-d ln Q / dy."""
    if fam == "lognormal":
        z = (y - log(m)) / w
        return float(exp(norm.logpdf(z) - norm.logsf(z)) / w)
    if fam == "loglogistic":
        return float((1.0 - exp(log_survival(y, fam, m, w))) / w)
    if fam == "pareto":
        return 1.0 / w if y > 0.0 else 0.0
    raise ValueError(fam)


def inverse_survival(q, fam, m, w):
    """y with Q(y) = q."""
    if fam == "lognormal":
        return log(m) + w * float(norm.isf(q))
    if fam == "loglogistic":
        return log(m) + w * log((1.0 - q) / q)
    if fam == "pareto":
        return -w * log(q)
    raise ValueError(fam)


def share(x, curve, fam, m, w, eps=1.0):
    """s(x): share of the cooling gas that condenses where t_cool/t_ff = x (eps = share of it that is lifted)."""
    return eps * exp(log_survival(curve.ln_lift(x), fam, m, w))


def steepness(x, curve, fam, m, w):
    """-d ln s / d ln x: the switch steepness at x (the n (1 - s) of HL1's switch)."""
    y = curve.ln_lift(x)
    return hazard(y, fam, m, w) / curve.gamma(y)


def pinned(f, curve, fam, m, w, eps=1.0):
    """Steady t_cool/t_ff where s(x_s) = f, and the steepness there."""
    if f >= eps:
        raise ValueError("lifted share below the hole's share")
    y = inverse_survival(f / eps, fam, m, w)
    return exp(curve.ln_r(y)), hazard(y, fam, m, w) / curve.gamma(y)


def critical_gain(tau, t_e=5.0 / 3.0, t_c=0.1, k=40, hi=400.0):
    """Largest loop gain G for which the HL1 loop is steady at delay tau (time in t_cool)."""
    g = lambda G: hl.growth(G, t_e, t_c, tau, k)[0]  # noqa: E731
    lo = hl.A_COOL * (1.0 + 1e-6)
    if g(lo) >= 0.0:
        return None
    if g(hi) < 0.0:
        return hi
    return brentq(g, lo, hi, xtol=1e-10)


def lognormal_for(target, f, curve, tau, eps=1.0, **kw):
    """Narrowest log-normal lift spread that pins x_s = target and stays steady at delay tau; its median lift."""
    y = curve.ln_lift(target)
    z = float(norm.isf(f / eps))
    h = exp(norm.logpdf(z) - norm.logsf(z))
    e_max = critical_gain(tau, **kw) / hl.A_COOL
    w = h / (curve.gamma(y) * e_max)
    return w, exp(y - w * z)


def pareto_for(target, f, curve, eps=1.0):
    """Power-law tail (u >= 1, Q = u^(-1/w)) that pins x_s = target: its scale w and the steepness."""
    y = curve.ln_lift(target)
    w = y / log(eps / f)
    return w, 1.0 / (w * curve.gamma(y))
