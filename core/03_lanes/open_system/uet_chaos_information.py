"""Wave H5 (topic 0.10): chaos as new state values, and what making them costs.

Question (topic 0.10 design 2026-12-10, author 'Start H5'): the author's picture is "chaos = information
accumulating", and information = state values that changed (author, 2026-12). How fast does a chaotic flow make
new state values, and how does the least energy that rate needs compare with what viscosity actually burns?

Physics (plain): in a chaotic flow two almost equal states drift apart at rate lambda; every e-fold a new digit of
the state becomes distinguishable (Kolmogorov-Sinai entropy h = sum of positive Lyapunov exponents, Pesin).
A steady flow cannot keep piling digits up, so old ones must be wiped at the same rate; wiping costs at least
k_B T per nat (Landauer; the author's killed bit, 2 k_B T ln 2 per bit, doubles it). [AI reading of the author.]

[AI derivation and numerics; core/05_tests/physics/test_chaos_information.py]
1. Lyapunov machinery checked on known cases: logistic map at r = 4 (lambda = ln 2 exactly) and Lorenz 1963
   (sum of exponents = -(sigma + 1 + beta) exactly, largest about 0.906).
2. Cascade (H4 Sabra model): the largest exponent grows as viscosity falls, lambda tau_K stays near 0.02
   (1/tau_K scaling of Kolmogorov 1941; Ruelle 1982).
3. 3D turbulence estimate (Ruelle 1982 scaling, O(1) prefactor not known): h per unit mass ~ 1/(rho eta^3 tau_K),
   one new nat per Kolmogorov cell per Kolmogorov time. The least wiping power is k_B T h, and
       burn / least wiping = eps / (k_B T h) = rho eta^3 u_K^2 / (k_B T) = rho nu^(11/4) eps^(-1/4) / (k_B T),
   the kinetic energy of the smallest eddy over the thermal energy. About 1e8 for air and water in everyday
   turbulence: the flow burns far more than its information needs. Laminar flow (H2) burns with h = 0.
4. The ratio reaches 1 only where the smallest eddy carries k_B T, where thermal noise takes over and the H1 fluid
   description ends (Bandak, Goldenfeld, Mailybaev, Eyink 2022, Phys. Rev. E 105, 065113 [recall]).

Nearest known theory: Pesin identity; Ruelle 1982 (Commun. Math. Phys. 87, 287) degrees of freedom of turbulence;
Landauer 1961. Not UET-distinct; the link "information made = information that must be wiped" is an AI reading.
"""

from __future__ import annotations

import math

import numpy as np

K_B = 1.380649e-23
ct = __import__("importlib").import_module("core.03_lanes.open_system.uet_cascade_throughput")


def logistic_lyapunov(n=200_000, x0=0.3141592653, r=4.0):
    x, s = x0, 0.0
    for _ in range(n):
        s += math.log(abs(r * (1.0 - 2.0 * x)))
        x = r * x * (1.0 - x)
    return s / n


def lorenz_rhs(x, s=10.0, r=28.0, b=8.0 / 3.0):
    return np.array([s * (x[1] - x[0]), x[0] * (r - x[2]) - x[1], x[0] * x[1] - b * x[2]])


def lorenz_jac(x, s=10.0, r=28.0, b=8.0 / 3.0):
    return np.array([[-s, s, 0.0], [r - x[2], -1.0, -x[0]], [x[1], x[0], -b]])


def lorenz_spectrum(T=500.0, dt=0.01, s=10.0, r=28.0, b=8.0 / 3.0):
    """Benettin-QR Lyapunov spectrum with RK4 on state and tangent vectors."""
    x = np.array([1.0, 1.0, 20.0])
    for _ in range(2000):
        x = _rk4_pair(x, np.eye(3), dt, s, r, b)[0]
    Q = np.eye(3)
    acc = np.zeros(3)
    n = int(T / dt)
    for _ in range(n):
        x, Y = _rk4_pair(x, Q, dt, s, r, b)
        Q, R = np.linalg.qr(Y)
        d = np.sign(np.diag(R))
        Q, R = Q * d, (R.T * d).T
        acc += np.log(np.abs(np.diag(R)))
    return acc / T


def _rk4_pair(x, Y, dt, s, r, b):
    def f(x, Y):
        return lorenz_rhs(x, s, r, b), lorenz_jac(x, s, r, b) @ Y
    k1 = f(x, Y)
    k2 = f(x + dt / 2 * k1[0], Y + dt / 2 * k1[1])
    k3 = f(x + dt / 2 * k2[0], Y + dt / 2 * k2[1])
    k4 = f(x + dt * k3[0], Y + dt * k3[1])
    return (x + dt / 6 * (k1[0] + 2 * k2[0] + 2 * k3[0] + k4[0]),
            Y + dt / 6 * (k1[1] + 2 * k2[1] + 2 * k3[1] + k4[1]))


def sabra_lyapunov(nu, T=150.0, dt=2e-3, N=16, renorm=25, d0=1e-9, spin=50.0):
    """Largest Lyapunov exponent of the H4 cascade (two nearby runs, renormalised) and the mean eps."""
    k = ct.shells(N)
    f = np.zeros(N, complex)
    f[0] = 0.05 * (1 + 1j)
    rng = np.random.default_rng(0)
    u = 0.1 * (rng.normal(size=N) + 1j * rng.normal(size=N)) * k ** (-1 / 3)
    u = ct.evolve(u, k, nu, f, dt, spin)
    v = rng.normal(size=N) + 1j * rng.normal(size=N)
    v = u + d0 * v / np.linalg.norm(v)
    s = eps = 0.0
    steps = int(T / dt)
    for i in range(1, steps + 1):
        u = ct.step(u, k, nu, f, dt)
        v = ct.step(v, k, nu, f, dt)
        eps += 2 * nu * float(np.sum(k * k * np.abs(u) ** 2))
        if i % renorm == 0:
            d = float(np.linalg.norm(v - u))
            s += math.log(d / d0)
            v = u + (v - u) * d0 / d
    return s / T, eps / steps


def info_rate_per_mass(nu, eps, rho):
    """Ruelle estimate: one nat per Kolmogorov cell per Kolmogorov time (nats / s / kg; O(1) prefactor unknown)."""
    s = ct.kolmogorov_scales(nu, eps)
    return 1.0 / (rho * s["eta"] ** 3 * s["tau"])


def least_wipe_power(nu, eps, rho, T, per_nat=1.0):
    """k_B T per nat (Landauer); per_nat = 2 for the author's killed bit."""
    return per_nat * K_B * T * info_rate_per_mass(nu, eps, rho)


def burn_over_wipe(nu, eps, rho, T):
    return rho * nu**2.75 * eps**-0.25 / (K_B * T)


def examples() -> dict:
    """Air and water at eps = 1e-3 W/kg [AI choice of typical values], 293 K."""
    out = {}
    for name, nu, rho in (("air", 1.5e-5, 1.2), ("water", 1.0e-6, 998.2)):
        out[name] = {"nats_per_s_per_kg": info_rate_per_mass(nu, 1e-3, rho),
                     "least_wipe_W_per_kg": least_wipe_power(nu, 1e-3, rho, 293.15),
                     "burn_over_least_wipe": burn_over_wipe(nu, 1e-3, rho, 293.15)}
    return out


if __name__ == "__main__":  # pragma: no cover
    print(examples())
