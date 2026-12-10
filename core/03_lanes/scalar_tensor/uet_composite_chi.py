"""Wave MS2 (core, matter sector): chi as the low-energy field of a bosonic composite (route B, Theory Card 1b).

Question: in route B ordinary matter is Standard Model fermions, and chi is kept as the low-energy field of a bosonic
composite (an atom, a nucleon pair). What does chi's contact term lambda|chi|^4 capture of the real two-body force, what is the
next term, and below what energy can chi be trusted?

Physics (plain): two composites with a force of finite range R scatter, at low energy, as if they were points: only the
scattering length a matters, and that is exactly what lambda = 8 pi a m carries (SI-1). The size shows up next, as the
effective range r_e in k cot(delta) = -1/a + r_e k^2/2 (Bethe 1949); in chi language that is a derivative contact term
|chi|^2 grad^2 |chi|^2 whose coefficient must be measured or computed from the composite (MS3), not taken from the action.
Once k r_e ~ 1 (or k R ~ 1) the expansion fails and chi must give way to the constituents.

[AI derivation; core/05_tests/physics/test_composite_chi.py]
1. Square well or barrier of height V0 and radius R (AI choice of model force): analytic s-wave phase shift,
   tan(delta + kR) = (k/K) tan(KR), K^2 = k^2 - 2 mu V0 (hyperbolic for a barrier); checked against Numerov integration.
2. a and r_e in closed form; hard-core limit a -> R, r_e -> 2R/3 through the general code path.
3. EFT error: the contact (leading order) amplitude errs by O(k^2), adding r_e makes it O(k^4).
4. Helium (recalled values, not confronted: a about 100 Angstrom, r_e about 7.3 Angstrom): the thermal k r_e reaches 1 near
   0.2 K, so chi with lambda|chi|^4 alone holds for helium gas only below about 0.2 K; at 300 K, k r_e is about 36 and
   about 13 partial waves (k times a 2.6 Angstrom core) contribute. This is why H3 failed at room temperature.

Nearest known theory: effective range theory (Bethe 1949), short-range EFT (Kaplan, Savage and Wise 1998; Braaten and
Hammer 2006). Not UET-distinct. What the action does NOT fix: a and r_e of any real composite.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.optimize import brentq

HBAR = 1.054571817e-34
K_B = 1.380649e-23
M_HE4 = 6.6464731e-27
A_HE = 1.0e-8  # m [recall, as in T015/H3]
RE_HE = 7.3e-10  # m [recall]
CORE_HE = 2.6e-10  # m [recall]


def phase_shift_step(k, V0, R, mu=0.5):
    """s-wave phase shift for V = V0 (r < R), 0 outside; hbar = 1. V0 < 0 well, V0 > 0 barrier."""
    q2 = k * k - 2.0 * mu * V0
    if q2 > 0:
        q = math.sqrt(q2)
        t = (k / q) * math.tan(q * R)
    else:
        q = math.sqrt(-q2)
        t = (k / q) * math.tanh(q * R)
    return math.atan(t) - k * R


def phase_shift_numerov(k, V0, R, mu=0.5, N=20000):
    """Second route: integrate u'' = (2 mu V - k^2) u from 0 to R with Numerov, match to sin(kr + delta) outside."""
    h = R / N
    f = 2.0 * mu * V0 - k * k
    w = 1.0 - h * h * f / 12.0
    u0, u1 = 0.0, h
    for _ in range(N - 1):
        u0, u1 = u1, ((12.0 - 10.0 * w) * u1 - w * u0) / w
    # derivative at R from the last two points (exact for the interior solution form via one Numerov-consistent step)
    u2 = ((12.0 - 10.0 * w) * u1 - w * u0) / w
    du = (u2 - u0) / (2.0 * h)
    return math.atan2(k * u1, du) - k * R


def k_cot_delta(k, V0, R, mu=0.5):
    return k / math.tan(phase_shift_step(k, V0, R, mu))


def scattering_length(V0, R, mu=0.5):
    q2 = -2.0 * mu * V0
    if q2 > 0:
        q = math.sqrt(q2)
        return R * (1.0 - math.tan(q * R) / (q * R))
    q = math.sqrt(-q2)
    return R * (1.0 - math.tanh(q * R) / (q * R))


def effective_range(V0, R, mu=0.5):
    """r_e = R - R^3/(3 a^2) + 1/(q0^2 a) for a well (q0^2 = -2 mu V0); for a barrier q0^2 -> -kappa^2."""
    a = scattering_length(V0, R, mu)
    q02 = -2.0 * mu * V0
    return R - R**3 / (3.0 * a * a) - 1.0 / (q02 * a)


def amplitude_error(k, V0, R, order, mu=0.5):
    """|f_EFT - f_true| / |f_true| with f = 1/(k cot delta - i k); order 0 = contact only, 1 = with r_e."""
    a, re = scattering_length(V0, R, mu), effective_range(V0, R, mu)
    kc = -1.0 / a + (0.5 * re * k * k if order >= 1 else 0.0)
    f_eft = 1.0 / complex(kc, -k)
    f_true = 1.0 / complex(k_cot_delta(k, V0, R, mu), -k)
    return abs(f_eft - f_true) / abs(f_true)


def lam_from_a(a, m):
    """SI-1 matching in natural units: lambda = 8 pi a m."""
    return 8.0 * math.pi * a * m


def thermal_k(T, m=M_HE4):
    """k of two atoms at relative kinetic energy k_B T (reduced mass m/2)."""
    return math.sqrt(2.0 * (m / 2.0) * K_B * T) / HBAR


def validity_temperature(r, m=M_HE4):
    """Temperature where k(T) r = 1."""
    return brentq(lambda T: thermal_k(T, m) * r - 1.0, 1e-12, 1e6, xtol=1e-16, rtol=1e-12)


def helium_report() -> dict:
    return {"T_kre_1_K": validity_temperature(RE_HE), "k_re_300K": thermal_k(300.0) * RE_HE,
            "partial_waves_300K": thermal_k(300.0) * CORE_HE}


if __name__ == "__main__":  # pragma: no cover
    print(helium_report())
