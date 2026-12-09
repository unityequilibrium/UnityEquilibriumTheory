"""Wave HJ1 (topic 0.26): how do the ledger (apparent horizon) and the capacity (event horizon) join?

Question (author, chat 2026-12-09, "Research the join"): wave TH1 (C_TWO_HORIZONS) found that the apparent (Hubble)
horizon R_A = c/H books all the heat of the behaviour that flows through it, while the future event horizon R_E (the
author's "what can be seen", the edge of reach) books only 1/4 of it in the end. What law ties the two?

Established physics used: flat FRW; Gibbons-Hawking entropy S = pi R^2 / L_P^2 (k_B = 1) of a horizon of radius R;
de Sitter radius R_L = c/H_L, H_L = H0 sqrt(OL) [standard]. Field: horizons in FRW (Bak & Rey 2000, Cai & Kim 2005)
[recall]; null energy condition and Hdot <= 0 [standard].

[AI derivation; core/05_tests/physics/test_horizon_join.py]
1. Chain. If H never rises in the future (Hdot <= 0, i.e. rho + p >= 0, no phantom) and H -> H_L, then for t' > t
   a(t) e^{H_L (t'-t)} <= a(t') <= a(t) e^{H(t)(t'-t)}, so R_A(t) <= R_E(t) <= R_L:
   booked (ledger) <= reachable (capacity now) <= final capacity, and all three meet as t -> infinity.
   In entropy: S_A <= S_E <= S_L = 3 pi / (Lambda L_P^2).
2. Fill of the final capacity: S_A / S_L = (H_L / H)^2 = Omega_Lambda(a), exactly (flat). Today 0.685: the share of
   the final page already booked equals the dark-energy share. S_E / S_L = (R_E H_L)^2 = 0.905 today, the same
   number as the vacuum fill of C_HORIZON_CEILING (0.907 with its inputs).
3. The chain breaks exactly when the future is phantom: for one fluid of constant w, R_E / R_A = 2 / (-1 - 3w)
   (w < -1/3), which is >= 1 iff w >= -1. With w < -1 the ledger exceeds the capacity (R_A > R_E; with Planck matter
   and w = -1.1, R_E / R_A = 0.998 already today): what is booked
   would not fit inside what can ever be reached. So "the ledger never outgrows the capacity" is the null energy
   condition, the same condition as "the event-horizon area never falls" (C_HORIZON_CEILING).
4. Reading (AI): the event horizon is the ledger's last page. Lambda sets the size of the final page (S_L); the
   apparent horizon fills it; the event horizon is how much of it is already within reach. TH1's 1/4: the reach grows
   at a quarter of the booking rate near the end, while the gap between them closes.

What this does NOT fix: the value of Lambda (the size of the last page); why behaviour must stay non-phantom.
Not UET-distinct (horizon ordering under the NEC is standard).
"""

from __future__ import annotations

import math

from scipy.integrate import quad

OM, OR = 0.315, 9.1e-5
OL = 1.0 - OM - OR


def e_of_a(a: float, om: float = OM, orad: float = OR, w: float = -1.0) -> float:
    ode = 1.0 - om - orad
    return math.sqrt(orad * a ** -4 + om * a ** -3 + ode * a ** (-3 * (1 + w)))


def r_apparent(a: float, **k) -> float:
    return 1.0 / e_of_a(a, **k)


def r_event(a: float, **k) -> float:
    """a int_a^inf da'/(a'^2 E) = a int_0^(1/a) dx / E(1/x) (x = 1/a', finite interval)."""
    f = lambda x: 1.0 / e_of_a(1.0 / x, **k) if x > 0 else 0.0 if k.get("w", -1.0) < -1.0 else _limit(k)
    top = 1.0 / a
    cuts = sorted({c for c in (1e-6, 1e-3, 1e-1) if c < top} | {top})
    lo, s = 0.0, 0.0
    for hi in cuts:
        s += quad(f, lo, hi, limit=400, epsabs=1e-16, epsrel=1e-12)[0]
        lo = hi
    return a * s


def _limit(k: dict) -> float:
    """1/E at a -> infinity: 1/sqrt(OL) for w = -1; for w > -1 the integrand diverges integrably, use 0 (unused point)."""
    return 1.0 / (1.0 - k.get("om", OM) - k.get("orad", OR)) ** 0.5 if k.get("w", -1.0) == -1.0 else 0.0


def r_final(om: float = OM, orad: float = OR) -> float:
    """de Sitter radius c / H_L in units c/H0 (w = -1)."""
    return 1.0 / math.sqrt(1.0 - om - orad)


def omega_lambda(a: float, om: float = OM, orad: float = OR) -> float:
    return (1.0 - om - orad) / e_of_a(a, om=om, orad=orad) ** 2


def ledger_fill(a: float, **k) -> float:
    return (r_apparent(a, **k) / r_final(k.get("om", OM), k.get("orad", OR))) ** 2


def reach_fill(a: float, **k) -> float:
    return (r_event(a, **k) / r_final(k.get("om", OM), k.get("orad", OR))) ** 2


def ratio_single_fluid(w: float) -> float:
    """R_E / R_A for a flat universe with one fluid of constant w < -1/3."""
    return 2.0 / (-1.0 - 3.0 * w)


def report() -> dict:
    return {"ledger_fill_today": ledger_fill(1.0), "omega_lambda_today": omega_lambda(1.0),
            "reach_fill_today": reach_fill(1.0),
            "chain_a": {a: (r_apparent(a), r_event(a), r_final()) for a in (0.1, 1.0, 10.0)},
            "RE_over_RA_w": {w: ratio_single_fluid(w) for w in (-0.9, -1.0, -1.1)}}


if __name__ == "__main__":  # pragma: no cover
    print(report())
