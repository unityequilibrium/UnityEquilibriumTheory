"""Wave ST1 (core, store law of wave OS1): a time step for the store law that keeps stores non-negative, the shared ledger exact and
death times right, at any step size.

Question (owner, 2026-12-16: make the equations strong enough that a simulation built on them runs efficiently): the one-store law
(uet_one_store.py) is stepped in simulations. Which step rule never makes a store negative, keeps what members pass between them exactly,
and still kills a member at the right time?

Physics in words first [AI, written before the derivation]. A member takes in food in proportion to the body it has (g F) and burns
b F^m. If burn falls more slowly than the store (m < 1), near an empty store burning wins over eating, so a member below the level
F* = (b/g)^(1/(1-m)) runs down and is empty at a finite time: it dies. Above F* it grows. If burn falls faster than the store (m > 1) a
member settles at a carrying store and never empties. The usual way to forbid negative stores in a simulation (Patankar weights: scale
each loss by new/old store) acts near zero like a burn proportional to the store (m = 1), which never reaches zero: on the computer the
dying member becomes immortal, a store that shrinks for ever without being removed. Sharing towards the mean moves store between members
and keeps the total; a weighted average of non-negative stores is non-negative, so sharing cannot make a store negative.
Extreme cases: g = 0 (no food) is the pure burn of wave OS1 result 3 (constant burn, m = 0, dies at F0/b); m -> 1 is plain exponential
growth or decay at rate g - b.

Derivation [AI derivation; checked in core/05_tests/physics/test_store_step.py]
1. Bernoulli form. dF/dt = g F - b F^m, m != 1, F > 0. With u = F^(1-m): du/dt = (1-m)(g u - b), linear. With k = (1-m) g:
       u(t) = u0 e^(k t) - (1-m) b t phi(k t),      phi(x) = (e^x - 1)/x,  phi(0) = 1,
   exact for every t, so one step of any size is exact (g = 0 included through phi, no separate branch).
2. Death (m < 1). u reaches 0 at t_d = ln(u*/(u* - u0)) / k with u* = b/g, which exists iff u0 < u*, that is F0 < F*. Written as
   t_d = u0 L(x) / ((1-m) b), x = u0 g/b, L(x) = -ln(1-x)/x, L(0) = 1, it covers g = 0 (t_d = F0^(1-m)/((1-m) b)) without a branch
   and without cancellation for small g. After t_d the store stays 0.
   m > 1: k < 0 and u -> u*, the store settles at (g/b)^(1/(m-1)); no death.
3. Sharing at rate s among the living: F_i -> mean + (F_i - mean) e^(-s dt), exact, total kept, non-negative.
4. One step = half store step, full sharing step, half store step (Strang splitting): second order in dt for the coupled law, total of
   the shared part exact to rounding, stores never negative, deaths exact inside each store half-step.
5. Patankar step (Burchard, Deleersnijder and Meister 2003, modified Patankar Euler) for comparison:
       F_new = F (1 + dt g) / (1 + dt b F^(m-1)),
   positive for every dt, but for m < 1 it never reaches 0 in exact arithmetic (near zero it decays as F^(2-m) per step), so a
   simulation removes the member only when it falls below a chosen floor or underflows: the death time then depends on the step and the
   floor. Measured (g = 0.5, b = 1, m = 1/2, F0 = 1, t_d = 2.773): death time too late by 134 % at dt = 0.5, 33 % at 0.1, 3.9 % at
   0.01 and 0.38 % at 0.001 (floor 1e-6; 1e-12 gives 171, 41, 5.3, 0.63 %); first order in dt. The exact step has no such error.

Nearest known theory: the Bernoulli substitution (textbook ODE); von Bertalanffy growth dW/dt = a W^(2/3) - b W is the same class with
the powers exchanged; the threshold F* is a strong Allee effect of one member; Patankar-type and MPRK schemes (Burchard et al. 2003,
Kopecz and Meister 2018) are the field's positivity-preserving integrators for production-destruction systems. Not UET-distinct: the
gain is practical (exact steps of any size, deaths at the right time) and is measured in the test.

AI choices, not author requirements: intake in proportion to the store (c(F) R e = g F) and burn b F^m; other intake laws (constant
intake, saturating intake) are not of Bernoulli form and are not exact here. Noise, hits from outside and division (OS1) are not
included. What the action does not fix: g, b, m, s.
"""

from __future__ import annotations

import numpy as np

SMALL = 1e-8


def phi(x):
    """(e^x - 1)/x with phi(0) = 1, accurate near 0."""
    x = np.asarray(x, float)
    out = np.empty_like(x)
    small = np.abs(x) < SMALL
    out[small] = 1.0 + x[small] / 2.0 + x[small] ** 2 / 6.0
    out[~small] = np.expm1(x[~small]) / x[~small]
    return out


def death_time(F0, g, b, m):
    """Time at which a member with store F0 empties under dF/dt = g F - b F^m (m < 1); inf if it never does.
    t_d = u0 L(u0 g / b) / ((1 - m) b) with L(x) = -ln(1 - x)/x, L(0) = 1, so g = 0 goes through the same formula."""
    F0 = np.asarray(F0, float)
    if m >= 1.0:
        return np.full_like(F0, np.inf)
    u0 = F0 ** (1.0 - m)
    x = u0 * g / b
    out = np.full_like(F0, np.inf)
    dies = x < 1.0
    xd = x[dies]
    small = np.abs(xd) < SMALL
    L = np.where(small, 1.0 + xd / 2.0, -np.log1p(-np.where(small, 0.5, xd)) / np.where(small, 1.0, xd))
    out[dies] = u0[dies] * L / ((1.0 - m) * b)
    return out


def store_step(F, dt, g, b, m):
    """Exact step of dF/dt = g F - b F^m for every member; empty stores stay empty. Returns (F_new, time of death within the step or
    nan)."""
    F = np.asarray(F, float)
    t_die = np.full_like(F, np.nan)
    if m == 1.0:
        return F * np.exp((g - b) * dt), t_die
    alive = F > 0.0
    u0 = np.where(alive, F, 1.0) ** (1.0 - m)
    k = (1.0 - m) * g
    u = u0 * np.exp(k * dt) - (1.0 - m) * b * dt * phi(np.full_like(F, k * dt))
    out = np.zeros_like(F)
    ok = alive & (u > 0.0)
    out[ok] = u[ok] ** (1.0 / (1.0 - m))
    gone = alive & ~ok
    if gone.any():
        t_die[gone] = death_time(F[gone], g, b, m)
    return out, t_die


def share_step(F, dt, s):
    """Exact sharing towards the mean among the living (dead stores stay 0 and take no part)."""
    F = np.asarray(F, float).copy()
    alive = F > 0.0
    if alive.sum() > 1:
        mean = F[alive].mean()
        F[alive] = mean + (F[alive] - mean) * np.exp(-s * dt)
    return F


def step(F, dt, g, b, m, s):
    """Strang step: half store, full sharing, half store."""
    F, _ = store_step(F, dt / 2.0, g, b, m)
    F = share_step(F, dt, s)
    F, _ = store_step(F, dt / 2.0, g, b, m)
    return F


def run(F0, t_end, n, g, b, m, s):
    """n equal Strang steps from F0 to t_end."""
    F, dt = np.asarray(F0, float), t_end / n
    for _ in range(n):
        F = step(F, dt, g, b, m, s)
    return F


def patankar_step(F, dt, g, b, m):
    """Modified Patankar Euler step (Burchard et al. 2003) for dF/dt = g F - b F^m."""
    F = np.asarray(F, float)
    return F * (1.0 + dt * g) / (1.0 + dt * b * F ** (m - 1.0))


def rhs(F, g, b, m, s):
    """Right-hand side of the coupled law for all members alive (used for the reference solution)."""
    F = np.maximum(np.asarray(F, float), 0.0)
    return g * F - b * F**m + s * (F.mean() - F)
