"""Wave H2 (topic 0.10): viscosity is the layer-2 burn; the pipe's energy ledger.

Question (topic 0.10 design 2026-12-10, author 'Start H2'): in pipe flow from the H1 Navier-Stokes, does the
energy put through by the pressure split exactly into what is kept (motion) and what is burned (viscous heat),
and what does the burn choose when the flow settles?

Physics (plain): the pressure pushes water through the pipe; its work Delta P Q is the energy flowing through.
While the flow spins up part of it is kept as motion; once steady, all of it is burned to heat by viscosity
(author: behaviour = energy flowing through, ledger: through = kept + burned; layer 2: P = T sigma, C_B7).

[AI derivation; core/05_tests/physics/test_pipe_burn.py]
1. Steady Hagen-Poiseuille: u = G (R^2 - r^2)/(4 eta), G = Delta P / L, Q = pi R^4 G/(8 eta), and the burn
   Phi = 2 pi L int eta (du/dr)^2 r dr equals Delta P Q exactly (no store at steady state).
2. Spin-up from rest (Szymanski 1932): u = u_s - (2 G R^2/eta) sum_n J0(j_n r/R) exp(-j_n^2 nu t/R^2)/(j_n^3 J1(j_n));
   at every instant dK/dt = Delta P Q - Phi (K the kinetic store); the store fills to K_s = pi rho L G^2 R^6/(96 eta^2)
   and the slowest approach rate is j_1^2 nu/R^2 (j_1 = 2.405).
3. Helmholtz minimum: at fixed flux Q the Poiseuille profile burns least; any admissible change delta adds
   exactly Phi[delta] > 0 (the cross term vanishes). So laminar flow is MINIMUM entropy production at fixed flux,
   while at fixed Delta P the burn is Delta P Q; which extremum holds depends on what is held fixed
   (field map LITERATURE_MAP_MAXEP_2026-12-03: Gibbins and Haigh 2020).
4. Entropy production sigma = Phi/T; in information units Phi/(k_B T ln 2) bits per second (H5 uses this).

Nearest known theory: Hagen-Poiseuille, Szymanski start-up flow, Helmholtz-Korteweg minimum dissipation
(Lamb, Hydrodynamics; Batchelor 1967). Reproduces the field; not UET-distinct.
"""

from __future__ import annotations

import math

import numpy as np
from scipy.special import j0, j1, jn_zeros

K_B = 1.380649e-23


def steady_u(r, R, G, eta):
    return G * (R * R - np.asarray(r) ** 2) / (4.0 * eta)


def flux(u_of_r, R, n=1500):
    """Q = 2 pi int u r dr (Gauss-Legendre)."""
    x, w = np.polynomial.legendre.leggauss(n)
    r = 0.5 * R * (x + 1.0)
    return 2.0 * math.pi * float(np.sum(w * u_of_r(r) * r)) * 0.5 * R


def burn(du_of_r, R, L, eta, n=1500):
    """Phi = 2 pi L int eta (du/dr)^2 r dr."""
    x, w = np.polynomial.legendre.leggauss(n)
    r = 0.5 * R * (x + 1.0)
    return 2.0 * math.pi * L * eta * float(np.sum(w * du_of_r(r) ** 2 * r)) * 0.5 * R


def store(u_of_r, R, L, rho, n=1500):
    x, w = np.polynomial.legendre.leggauss(n)
    r = 0.5 * R * (x + 1.0)
    return math.pi * rho * L * float(np.sum(w * u_of_r(r) ** 2 * r)) * 0.5 * R


def spinup(R, G, eta, rho, t, nterms=200):
    """Return u(r) and du/dr(r) for the start-up flow at time t > 0."""
    nu = eta / rho
    jn = jn_zeros(0, nterms)
    a = 2.0 * G * R * R / eta / (jn**3 * j1(jn)) * np.exp(-jn**2 * nu * t / (R * R))

    def u(r):
        r = np.asarray(r, dtype=float)
        return steady_u(r, R, G, eta) - np.sum(a[:, None] * j0(np.outer(jn, r) / R), axis=0)

    def du(r):
        r = np.asarray(r, dtype=float)
        return -G * r / (2.0 * eta) + np.sum(a[:, None] * (jn[:, None] / R) * j1(np.outer(jn, r) / R), axis=0)

    return u, du


def ledger(R, L, G, eta, rho, t, h=None):
    """(dK/dt, Delta P Q - Phi) at time t; dK/dt by central difference."""
    h = h or 1e-4 * t
    Kp = store(spinup(R, G, eta, rho, t + h)[0], R, L, rho)
    Km = store(spinup(R, G, eta, rho, t - h)[0], R, L, rho)
    u, du = spinup(R, G, eta, rho, t)
    return (Kp - Km) / (2 * h), G * L * flux(u, R) - burn(du, R, L, eta)


def steady_store(R, L, G, eta, rho):
    return math.pi * rho * L * G * G * R**6 / (96.0 * eta * eta)


def poiseuille_fd(R, G, eta, N):
    """Second-order finite-volume solve of (1/r)(r u')' = -G/eta, u(R) = 0; returns (Q, Phi/L) on N cells."""
    h = R / N
    rc = (np.arange(N) + 0.5) * h
    rf = np.arange(N + 1) * h
    A = np.zeros((N, N))
    b = -G / eta * rc * h
    for i in range(N):
        if i > 0:
            A[i, i - 1] += rf[i] / h
            A[i, i] -= rf[i] / h
        if i < N - 1:
            A[i, i + 1] += rf[i + 1] / h
            A[i, i] -= rf[i + 1] / h
        else:
            A[i, i] -= rf[N] / (h / 2)  # wall u = 0 half a cell away
    u = np.linalg.solve(A, b)
    Q = 2 * math.pi * float(np.sum(u * rc * h))
    du = np.diff(np.concatenate([u, [0.0]])) / np.concatenate([np.full(N - 1, h), [h / 2]])
    phi = 2 * math.pi * eta * float(np.sum(du**2 * rf[1:] * np.concatenate([np.full(N - 1, h), [h / 2]])))
    return Q, phi


def example_water() -> dict:
    """Water at 20 C in a 1 m pipe of radius 5 mm at mean speed 0.1 m/s (Re about 1000)."""
    eta, rho, R, L, U, T = 1.0e-3, 998.2, 5e-3, 1.0, 0.1, 293.15
    G = 8 * eta * U / R**2
    Q = math.pi * R * R * U
    P = G * L * Q
    return {"Re": rho * U * 2 * R / eta, "delta_p_Pa": G * L, "burn_W": P,
            "entropy_W_per_K": P / T, "bits_per_s": P / (K_B * T * math.log(2.0))}


if __name__ == "__main__":  # pragma: no cover
    print(example_water())
