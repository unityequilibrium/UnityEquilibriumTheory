"""Card v2 layer 2: can a matter bath put friction on the dilaton? (wave V2-L2)

Question: in v1 the response field phi couples linearly to matter (portal h |chi|^2 phi), so a thermal chi bath gives
it ohmic friction, KMS noise and a burn rate (C_L2_FROM_ACTION, C_L2_SECOND_LAW). Card v2's light mode is the dilaton,
the candidate for the response lane (Card v2 section 8). Does a bath of matter damp it, and through which channel?

Setup [AI derivation; checked in core/05_tests/physics/test_card_v2_dilaton_bath.py]. Einstein frame of wave V2-EF,
homogeneous fields on a fixed Einstein metric (no expansion, no gravity backreaction), units M = 1:
    L = (1/2) qdot^T K(q) qdot - U(q) + xi(t) W(q),
q = (phi, chi_1, chi_2), K_ab = delta_ab / F + (3/2) F_a F_b / F^2 (degree -2), U = V / F^2 (degree 0). The bath is an
external time-dependent drive xi(t) acting through an interaction W(q) (AI model of a bath: any history xi(t)).
1. Shift charge. The dilatation k^a = q^a is a Killing vector of K and leaves U invariant, so
       Q = q^T K qdot   obeys   dQ/dt = xi(t) q . grad W.
   If the bath acts through mass ratios only (W of degree 0, as every degree-1 matter mass gives, V2-EF result 2),
   q . grad W = 0 and Q is conserved for every bath history: the homogeneous dilaton feels no friction at all.
2. Reversible exchange. With the orthogonal split of the field metric (J / F)(ds)^2 + h(ratio) of V2-EF result 1, the
   dilaton's kinetic energy is E_s = Q^2 / (2 q^T K q) = Q^2 F / (2 J): a function of the ratio fields only. The bath
   can move energy into or out of the dilaton while it moves the ratio, but returns it exactly when the ratio returns;
   in particular, once the ratio is back at its vacuum, ds/dt is back at its starting value.
3. Fixed masses break it. If the bath couples through a fixed mass (W = ln F, degree 2: an Einstein mass m / sqrt(F)),
   q . grad W = 2 and dQ/dt = 2 xi(t): the shift charge then changes, which is the channel a friction would need. Its
   strength is the dilaton charge of V2-SC, alpha_DEF = -(lam / 2 sqrt 2) f, so it is bounded by Cassini.
4. Waves. An inhomogeneous dilaton obeys d_mu (c d^mu sigma) = 0 with c = J / F set by the ratio fields. For a mode of
   wavenumber k and a ratio oscillation c = c0 (1 + eps cos(Omega t)), the mode is a Mathieu oscillator with
   frequency k (c cancels from it); energy changes secularly only near Omega = 2 k, where it grows at mu = eps k / 2
   (parametric resonance; a quantum of the ratio mode at m_r = 2 k decaying into two dilatons; the numerical rate
   approaches eps k / 2 with an error of order eps^2). For Omega << 2 k the energy returns after whole modulation
   cycles up to adiabatic corrections that vanish fast as Omega / 2 k -> 0 (5e-10 at Omega = 0.1 k, eps = 0.05). In v2 the ratio mode is heavy, so this channel needs k = m_r / 2, and
   its vertex is the dilaton-pair coupling of wave V2-GB, suppressed by X0 / F0 (about 1e-32 for a Higgs-like chi).
Consequence for layers 2-3 (AI interpretation): v1's burn law for the response field (ohmic friction from a linear
portal) has no counterpart for the v2 dilaton. Matter made by the fields cannot damp it; only fixed masses or the
pair channel at k = m_r / 2 can. If layers 2-3 need a mode that burns against matter, it is not the dilaton; the
remaining candidates are the heavy ratio (radial) mode and the O(2) Goldstone, which is an author choice of lane.
Nearest known theory: shift-symmetric (derivatively coupled) scalars and the Higgs-dilaton model's statement that the
dilaton couples only through derivatives; parametric resonance (Mathieu; preheating, Kofman, Linde and Starobinsky
1994). Not UET-distinct.
Not done here: expansion of the universe (Hubble friction is geometric, not a bath), quantum and thermal loops, the
damping of the heavy ratio mode itself.
"""

from __future__ import annotations

import math

import numpy as np


def _F_parts(card, q):
    phi, c1, c2 = q
    F = card.F(phi, c1 * c1 + c2 * c2)
    Fa = np.array([2 * card.xi_phi * phi, 2 * card.xi_chi * c1, 2 * card.xi_chi * c2])
    Fab = np.diag([2 * card.xi_phi, 2 * card.xi_chi, 2 * card.xi_chi])
    return F, Fa, Fab


def metric(card, q) -> np.ndarray:
    F, Fa, _ = _F_parts(card, q)
    return np.eye(3) / F + 1.5 * np.outer(Fa, Fa) / F**2


def metric_gradient(card, q) -> np.ndarray:
    """dK[c, a, b] = d K_ab / d q^c, analytic."""
    F, Fa, Fab = _F_parts(card, q)
    out = np.empty((3, 3, 3))
    for c in range(3):
        out[c] = (-np.eye(3) * Fa[c] / F**2
                  + 1.5 * (np.outer(Fab[:, c], Fa) + np.outer(Fa, Fab[:, c])) / F**2
                  - 3.0 * np.outer(Fa, Fa) * Fa[c] / F**3)
    return out


def potential(card, q) -> float:
    phi, c1, c2 = q
    X = c1 * c1 + c2 * c2
    return card.V(phi, X) / card.F(phi, X) ** 2


def potential_gradient(card, q) -> np.ndarray:
    phi, c1, c2 = q
    X = c1 * c1 + c2 * c2
    F, Fa, _ = _F_parts(card, q)
    dV = np.array([card.dV_dphi(phi, X), 2 * c1 * card.dV_dX(phi, X), 2 * c2 * card.dV_dX(phi, X)])
    return dV / F**2 - 2.0 * card.V(phi, X) * Fa / F**3


# bath interactions ----------------------------------------------------------------------------
def ratio_coupling(q) -> float:
    """W of degree 0 (a mass-ratio coupling): X / phi^2."""
    return (q[1] ** 2 + q[2] ** 2) / q[0] ** 2


def ratio_coupling_gradient(q) -> np.ndarray:
    phi, c1, c2 = q
    X = c1 * c1 + c2 * c2
    return np.array([-2 * X / phi**3, 2 * c1 / phi**2, 2 * c2 / phi**2])


def fixed_mass_coupling(card, q) -> float:
    """W = ln F (degree 2 in q . grad): the coupling a fixed Einstein mass m / sqrt(F) carries."""
    return math.log(card.F(q[0], q[1] ** 2 + q[2] ** 2))


def fixed_mass_coupling_gradient(card, q) -> np.ndarray:
    F, Fa, _ = _F_parts(card, q)
    return Fa / F


def drive(t: float, amps, freqs, phases) -> float:
    """A smooth bath history xi(t): a sum of sinusoids (AI choice; any history works for result 1)."""
    return float(sum(a * math.cos(w * t + p) for a, w, p in zip(amps, freqs, phases)))


# dynamics -------------------------------------------------------------------------------------
def _rhs(card, t, y, xi_of_t, grad_W):
    q, p = y[:3], y[3:]
    K = metric(card, q)
    qd = np.linalg.solve(K, p)
    dK = metric_gradient(card, q)
    force = 0.5 * np.einsum("cab,a,b->c", dK, qd, qd) - potential_gradient(card, q) + xi_of_t(t) * grad_W(q)
    return np.concatenate([qd, force])


def evolve(card, q0, qdot0, t_end: float, dt: float, xi_of_t, grad_W, record_every: int = 0):
    """RK4 for Hamilton's equations, p = K qdot. Returns final (q, qdot) and, if asked, a list of (t, q, qdot)."""
    y = np.concatenate([np.asarray(q0, float), metric(card, q0) @ np.asarray(qdot0, float)])
    n = int(round(t_end / dt))
    trace = []
    t = 0.0
    for i in range(n):
        k1 = _rhs(card, t, y, xi_of_t, grad_W)
        k2 = _rhs(card, t + dt / 2, y + dt / 2 * k1, xi_of_t, grad_W)
        k3 = _rhs(card, t + dt / 2, y + dt / 2 * k2, xi_of_t, grad_W)
        k4 = _rhs(card, t + dt, y + dt * k3, xi_of_t, grad_W)
        y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        t += dt
        if record_every and (i + 1) % record_every == 0:
            q = y[:3]
            trace.append((t, q.copy(), np.linalg.solve(metric(card, q), y[3:])))
    q = y[:3]
    return q, np.linalg.solve(metric(card, q), y[3:]), trace


def shift_charge(card, q, qdot) -> float:
    return float(np.asarray(q) @ metric(card, q) @ np.asarray(qdot))


def dilaton_energy(card, q, qdot) -> float:
    """E_s = Q^2 / (2 q^T K q) (result 2)."""
    Q = shift_charge(card, q, qdot)
    return Q * Q / (2.0 * float(np.asarray(q) @ metric(card, q) @ np.asarray(q)))


def dilaton_rate(card, q, qdot) -> float:
    """ds/dt with s = (1/2) ln J: Q / (J / F)."""
    return shift_charge(card, q, qdot) / float(np.asarray(q) @ metric(card, q) @ np.asarray(q))


# waves (result 4) -----------------------------------------------------------------------------
def mode_evolve(k: float, eps: float, Omega: float, t_end: float, dt: float, c0: float = 1.0):
    """(c sigma')' + c k^2 sigma = 0, c = c0 (1 + eps cos Omega t); RK4 in (sigma, pi = c sigma').
    Returns arrays t, E with E = pi^2 / (2 c) + c k^2 sigma^2 / 2."""
    c = lambda t: c0 * (1.0 + eps * math.cos(Omega * t))  # noqa: E731

    def f(t, y):
        return np.array([y[1] / c(t), -c(t) * k * k * y[0]])

    y = np.array([1.0, 0.0])
    n = int(round(t_end / dt))
    ts, Es = [0.0], [0.5 * c(0.0) * k * k]
    t = 0.0
    for _ in range(n):
        k1 = f(t, y); k2 = f(t + dt / 2, y + dt / 2 * k1)  # noqa: E702
        k3 = f(t + dt / 2, y + dt / 2 * k2); k4 = f(t + dt, y + dt * k3)  # noqa: E702
        y = y + dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
        t += dt
        ts.append(t)
        Es.append(y[1] ** 2 / (2 * c(t)) + 0.5 * c(t) * k * k * y[0] ** 2)
    return np.array(ts), np.array(Es)


def resonance_growth_rate(k: float, eps: float, t_end: float, dt: float) -> float:
    """Fitted amplitude growth rate mu at Omega = 2 k: E grows as exp(2 mu t)."""
    ts, Es = mode_evolve(k, eps, 2.0 * k, t_end, dt)
    half = len(ts) // 2
    slope = np.polyfit(ts[half:], np.log(Es[half:]), 1)[0]
    return 0.5 * slope
