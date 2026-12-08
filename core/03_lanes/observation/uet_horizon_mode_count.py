"""Wave MC1: does counting modes at the author's horizon change Padmanabhan's route to Lambda?

Question (theory problem 4, topic 0.26 page R14): Padmanabhan (1210.4174; with H. Padmanabhan,
1302.3226) counts the modes in a Hubble volume that cross the Hubble radius. In a universe made of a
Planck-scale de Sitter phase, a radiation phase and a Lambda de Sitter phase, the same number
N = (2/3pi) ln Q crosses in each phase (Q the expansion factor of each phase), and Lambda L_P^2 =
3 Q^-4 = 3 exp(-6 pi N); his postulate N = 4 pi mu gives 3 exp(-24 pi^2 mu) (mu = 1.19 for the
observed value). The author's horizon is the edge of what can be seen (chat 2026-12-02): the future
event horizon, not the Hubble radius. What changes if the modes are counted there?

Derivation [AI derivation]
1. A mode of comoving wavenumber k crosses a horizon of comoving radius r(a) when k = 1/r(a). The
   modes with wavenumber in (k, k + dk) inside the comoving sphere of that radius number
   dN = (4 pi r^3/3) k^2 dk/(2 pi^2) = (2/3pi) dk/k at crossing, for any horizon. Hence
   N(a1, a2) = (2/3pi) |ln(r(a1)/r(a2))| (Padmanabhan's eq. 4 when r = 1/(aH)).
2. The comoving event horizon is the conformal time still to come: chi_h(a) = int_a^inf da'/(a'^2 H).
   So d chi_h/d eta = -1 exactly: it shrinks at one comoving unit per unit conformal time at all
   times. A mode crosses it once, outward, and never comes back in. The Hubble radius grows in the
   radiation phase, which is what lets modes re-enter and makes Padmanabhan's three equal counts.
3. Padmanabhan's toy universe (H_P = 1, a_F = 1 at the end of inflation, a_Lambda = Q):
   H = 1 (a < 1), a^-2 (1 < a < Q), Q^-2 (a > Q). Integrating step 2 piecewise:
   chi_h = 1/a + 2Q - 2 (a < 1);  2Q - a (1 < a < Q);  Q^2/a (a > Q).
   Hubble radius: 1/a, a, Q^2/a. They agree only in the Lambda phase.
4. Counts per phase (A = 1/Q to F = 1, F to Lambda = Q, Lambda to C = Q^2):
   Hubble radius:  (2/3pi) ln Q each.
   Event horizon:  (2/3pi) ln((3Q - 2)/(2Q - 1)) -> (2/3pi) ln(3/2) = 0.086,
                   (2/3pi) ln((2Q - 1)/Q)       -> (2/3pi) ln 2 = 0.147,
                   (2/3pi) ln Q (same as Hubble).
   With the observed Lambda, ln Q = 70.2 and the Hubble count is 14.9 per phase.
5. So at the author's horizon the late-phase count, and with it Lambda L_P^2 = 3 exp(-6 pi N), is
   unchanged; the free number mu is not removed. What is lost is the equality of the three counts
   (N is not "conserved" across phases), and with it Padmanabhan's reason for fixing N at the
   Planck-scale end of inflation (point D): at D no mode crosses the event horizon.

Nearest known theory: Padmanabhan's CosMIn (above); the event horizon as the conformal time to
come is textbook (e.g. Rindler 1956 horizons). Not UET-distinct: the late-phase formula is his.
What it does NOT fix: the value of N (or mu); the inflation scale; any Planck-scale physics.
AI inputs: the toy universe is Padmanabhan's; the LambdaCDM numbers in `lcdm_post_inflation_count`
(Omega_m = 0.31, Omega_r = 9.1e-5) are illustrative, not fitted.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad

TWO_OVER_3PI = 2.0 / (3.0 * math.pi)


def modes_crossed(r1: float, r2: float) -> float:
    """Number of modes in the horizon sphere crossing a horizon that goes from comoving radius r1 to r2."""
    return TWO_OVER_3PI * abs(math.log(r1 / r2))


# --- Padmanabhan's three-phase toy universe (H_P = 1, a_F = 1, a_Lambda = Q) -------------------------

def hubble_toy(a: float, Q: float) -> float:
    if a <= 1.0:
        return 1.0
    if a <= Q:
        return a**-2
    return Q**-2


def hubble_radius_toy(a: float, Q: float) -> float:
    """Comoving Hubble radius 1/(aH)."""
    return 1.0 / (a * hubble_toy(a, Q))


def event_horizon_toy(a: float, Q: float) -> float:
    """Comoving event horizon chi_h(a) = int_a^inf da'/(a'^2 H), closed form (step 3)."""
    if a <= 1.0:
        return 1.0 / a + 2.0 * Q - 2.0
    if a <= Q:
        return 2.0 * Q - a
    return Q * Q / a


def event_horizon_numeric(a: float, H, breaks=()) -> float:
    """Comoving event horizon by direct quadrature of its definition (second route).
    Integrates in u = ln a' so that int da'/(a'^2 H) = int e^{-u}/H du; the de Sitter tail beyond the
    last break is added in closed form (H constant there)."""
    pts = sorted(b for b in breaks if b > a)
    last = pts[-1] if pts else a
    total = 0.0
    lo = math.log(a)
    for b in pts:
        hi = math.log(b)
        total += quad(lambda u: math.exp(-u) / H(math.exp(u)), lo, hi, epsabs=0.0, epsrel=1e-13, limit=200)[0]
        lo = hi
    return total + 1.0 / (last * H(last * (1.0 + 1e-12)))


def phase_counts(Q: float, horizon: str) -> tuple[float, float, float]:
    """Modes crossing the chosen horizon during inflation (A to F), the radiation phase (F to Lambda)
    and the Lambda phase (Lambda to C), with A = 1/Q, F = 1, Lambda = Q, C = Q^2 (Padmanabhan's
    parallelogram)."""
    r = hubble_radius_toy if horizon == "hubble" else event_horizon_toy
    a_A, a_F, a_L, a_C = 1.0 / Q, 1.0, Q, Q * Q
    return (modes_crossed(r(a_A, Q), r(a_F, Q)), modes_crossed(r(a_F, Q), r(a_L, Q)),
            modes_crossed(r(a_L, Q), r(a_C, Q)))


def lambda_planck_from_count(n: float) -> float:
    """Lambda L_P^2 = 3 Q^-4 with Q = exp(3 pi N / 2) (Padmanabhan 1210.4174 eq. 3 and 8)."""
    return 3.0 * math.exp(-6.0 * math.pi * n)


def log_q_from_lambda(lam_lp2: float) -> float:
    return 0.25 * math.log(3.0 / lam_lp2)


# --- LambdaCDM after inflation (units c/H0, a = 1 today) ---------------------------------------------

def hubble_lcdm(a: float, om: float = 0.31, orad: float = 9.1e-5) -> float:
    return math.sqrt(om * a**-3 + orad * a**-4 + (1.0 - om - orad))


def event_horizon_lcdm(a: float, om: float = 0.31, orad: float = 9.1e-5) -> float:
    """Comoving event horizon in c/H0 by quadrature in ln a, plus the de Sitter tail beyond a = 1e4."""
    H = lambda x: hubble_lcdm(x, om, orad)
    return event_horizon_numeric(a, H, breaks=(1e-6, 1e-3, 1.0, 1e2, 1e4))


def event_horizon_grid(a: float, n: int, om: float = 0.31, orad: float = 9.1e-5, a_max: float = 1e4) -> float:
    """Same integral on a fixed trapezoid grid of n intervals in ln a (for the convergence test)."""
    u = np.linspace(math.log(a), math.log(a_max), n + 1)
    f = np.exp(-u) / np.array([hubble_lcdm(math.exp(x), om, orad) for x in u])
    return float(np.sum(0.5 * (f[1:] + f[:-1]) * np.diff(u))) + 1.0 / (a_max * hubble_lcdm(a_max, om, orad))


def lcdm_post_inflation_count(a_end: float = 1e-28, om: float = 0.31, orad: float = 9.1e-5) -> dict:
    """Modes crossing the event horizon from the end of inflation (a_end, any a << a_eq) to today,
    and the factor by which the comoving event horizon shrank."""
    c0, c1 = event_horizon_lcdm(a_end, om, orad), event_horizon_lcdm(1.0, om, orad)
    return {"chi_h_end": c0, "chi_h_today": c1, "shrink_factor": c0 / c1, "N": modes_crossed(c0, c1)}


if __name__ == "__main__":
    lnQ = log_q_from_lambda(3.4e-122)
    Q = math.exp(lnQ)
    print("ln Q", lnQ, "N per phase (Hubble)", TWO_OVER_3PI * lnQ, "mu", TWO_OVER_3PI * lnQ / (4 * math.pi))
    print("Hubble", phase_counts(Q, "hubble"))
    print("event ", phase_counts(Q, "event"))
    print("LCDM  ", lcdm_post_inflation_count())
