"""Wave SW8: the lag between gradient and storms tells where the damping sits (layer-3 store law, two stores).

Question (owner chose "Derive the lag", 2026-12-18): Thompson and Barnes 2014 and the store law give the BAM
the same natural frequency and the same decay. They differ in where the fast damping sits: Thompson and
Barnes put it on the gradient (recovery time r about 4 days, "diabatic processes and vertical motions"); the
store law lets only radiation restore the gradient (tau_b about 40 days) and puts the rest on the storms as
their self-limit (RC5 map). How far apart are the two lags between the gradient and the eddy heat flux, for
the same frequency and decay, when weather noise drives the pair?

Physics in words (note NOTE_CORE_FIXED_NUMBERS_2026-12-18.md, sections 5 and 6): the gradient b feeds the
storms F; the storms erode the gradient. If the storms damp themselves fast, they follow the gradient closely
and peak soon after it; if instead the gradient is pulled back fast and the storms keep going, the storms
peak later in the cycle. Extreme cases: no damping at all gives a quarter-period lag; very strong storm
self-damping gives a lag near zero.

Model (linearised RC4 / Thompson and Barnes 2014 eqs. as written by Moon et al. 2021, eqs. 34-35):
    db/dt = -gamma b - c F,         dF/dt = a b - delta F + noise
Noise acts on F only (weather, as in Thompson and Barnes eq. 34); AI choice, and the module also allows noise
on b. Placement A (field): gamma = D, delta = 0. Placement B (store law): gamma = 1/tau_b, delta = D - gamma.
Both keep the same trace -D and determinant w0^2 = a c + gamma delta.

[AI derivation]
1. Write X = (b, F), dX = A X dt + Q^(1/2) dW, A = [[-gamma, -c], [a, -delta]], Q = diag(q_b, q_F).
2. Stationary covariance S solves A S + S A^T + Q = 0 (Lyapunov). For 2x2 it has a closed form; the code
   solves the 3 linear equations for S11, S12, S22.
3. Lagged covariance for tau >= 0: C(tau) = <X(t+tau) X(t)^T> = expm(A tau) S, so
   <F(t+tau) b(t)> = [expm(A tau) S]_{21}; for tau < 0, <F(t+tau) b(t)> = [S expm(A |tau|)^T]_{21}.
4. The correlation of b with later F, normalised by sqrt(S11 S22), does not change if F is rescaled, so for
   fixed a c it depends only on gamma, delta and a c: the lag is set by frequency, decay and the split.
5. Undamped limit (gamma = delta = 0) with small noise-free motion: F follows b a quarter cycle later,
   lag = (pi/2)/w0. The test checks this through the general code path with small damping.

Nearest theory: the Thompson and Barnes 2014 stochastic oscillator and the Ornstein-Uhlenbeck lagged
covariance (field-standard, e.g. Gardiner, Handbook of Stochastic Methods [AI memory]). What the store law
adds: the split gamma = 1/tau_b, fixed from outside. Not UET-distinct in method; the gain is a lag number for
each placement from published constants, to be confronted with a measured lag.
"""

from __future__ import annotations

import numpy as np
from scipy.linalg import expm


def drift(gamma, delta, a, c):
    return np.array([[-gamma, -c], [a, -delta]], dtype=float)


def stationary_cov(A, q_b=0.0, q_F=1.0):
    """Solve A S + S A^T + Q = 0 for symmetric 2x2 S."""
    a11, a12 = A[0]
    a21, a22 = A[1]
    M = np.array([
        [2 * a11, 2 * a12, 0.0],
        [a21, a11 + a22, a12],
        [0.0, 2 * a21, 2 * a22],
    ])
    s11, s12, s22 = np.linalg.solve(M, -np.array([q_b, 0.0, q_F]))
    return np.array([[s11, s12], [s12, s22]])


def cross_corr(tau, A, S):
    """corr(b(t), F(t + tau)) for scalar tau."""
    if tau >= 0:
        C = expm(A * tau) @ S
        v = C[1, 0]
    else:
        C = S @ expm(A * (-tau)).T
        v = C[1, 0]
    return v / np.sqrt(S[0, 0] * S[1, 1])


def peak_lag(A, S, tmax, n=4001):
    """Lag (days) at which F correlates most with earlier b, refined by a parabola."""
    t = np.linspace(-tmax, tmax, n)
    r = np.array([cross_corr(x, A, S) for x in t])
    i = int(np.argmax(r))
    if 0 < i < n - 1:
        y0, y1, y2 = r[i - 1], r[i], r[i + 1]
        h = t[1] - t[0]
        den = y0 - 2 * y1 + y2
        return t[i] + (0.5 * h * (y0 - y2) / den if den != 0 else 0.0), r[i]
    return t[i], r[i]


def placements(w0sq, D, tau_b):
    """Field placement (damping on gradient) and store-law placement (radiation on gradient, rest on storms).

    Returns two (gamma, delta, a, c) tuples with the same trace -D and determinant w0sq; a = c chosen (the
    normalised lag does not depend on the a/c ratio)."""
    field = (D, 0.0)
    g = 1.0 / tau_b
    store = (g, D - g)
    out = []
    for gamma, delta in (field, store):
        ac = w0sq - gamma * delta
        if ac <= 0:
            raise ValueError("no oscillation with this split")
        out.append((gamma, delta, np.sqrt(ac), np.sqrt(ac)))
    return out


def lags(w0sq, D, tau_b, q_b=0.0, q_F=1.0, tmax=None):
    if tmax is None:
        tmax = 2 * np.pi / np.sqrt(w0sq)
    res = []
    for p in placements(w0sq, D, tau_b):
        A = drift(*p)
        S = stationary_cov(A, q_b, q_F)
        res.append(peak_lag(A, S, tmax))
    return res


if __name__ == "__main__":
    # Published constants: Thompson and Barnes 2014 via Moon et al. 2021 (alpha mu about 0.05 per day^2,
    # r about 4 days, so D about 0.25 per day); Held-Suarez tau_a = 40 days.
    for q_b in (0.0, 0.5, 1.0):
        (lf, rf), (ls, rs) = lags(0.05, 0.25, 40.0, q_b=q_b)
        print(f"q_b/q_F={q_b}: field lag {lf:.2f} d (corr {rf:.2f}); store-law lag {ls:.2f} d (corr {rs:.2f})")
