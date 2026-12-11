"""Wave H4 (topic 0.10): the Kolmogorov cascade as energy flowing through.

Question (topic 0.10 design 2026-12-10, author 'Start H4'): when energy is put into the largest eddies, is the rate
that flows through every smaller scale fixed by the large scales alone, with viscosity only choosing WHERE it is
burned (author: behaviour = energy flowing through, not burning)?

Physics (plain): stirring puts energy into big eddies; it passes to smaller and smaller eddies without loss and is
burned only at the smallest scale eta_K = (nu^3/eps)^(1/4). Lowering the viscosity moves the burn to smaller
scales but leaves the throughput eps unchanged (the dissipative anomaly, the "zeroth law" of turbulence).

Model [AI choice]: the field's Sabra shell model (L'vov, Podivilov, Pomyalov, Procaccia, Vandembroucq 1998,
Phys. Rev. E 58, 1811): one complex velocity u_n per shell k_n = k0 2^n,
    du_n/dt = i(a k_(n+1) u_(n+2) u*_(n+1) + b k_n u_(n+1) u*_(n-1) - c k_(n-1) u_(n-1) u_(n-2)) - nu k_n^2 u_n + f_n,
a = 1, b = -1/2, c = -(a + b). It keeps the two quadratic invariants of 3D Navier-Stokes analogues (energy
sum |u_n|^2 and helicity sum (a/c)^n |u_n|^2) and the local cascade; it is NOT derived from the H1 Navier-Stokes.
The 3D-NS statement it stands for is Kolmogorov's exact 4/5 law, <dU_L^3> = -(4/5) eps r.

[AI derivation and numerics; core/05_tests/physics/test_cascade_throughput.py]
1. The nonlinear term conserves energy and helicity exactly (a + b + c = 0).
2. Ledger: dE/dt = injection - burn at every instant; flux through shell n Pi_n = -sum_(m<=n) 2 Re(u_m* N_m).
3. Numerics (integrating-factor RK4): over a 100-fold drop in nu, eps changes by under a factor 2 (laminar flow
   would drop 100-fold), the burn peak moves by (3/4) log2(100) = 5 shells, Pi_n = eps across the inertial shells,
   and <|u_n|^2> ~ k_n^(-zeta2) with zeta2 near 2/3 (Sabra's intermittent value is about 0.72).
4. Kolmogorov scales: eta_K = (nu^3/eps)^(1/4), tau_K = (nu/eps)^(1/2), u_K = (nu eps)^(1/4), and nu (u_K/eta_K)^2 = eps.

Nearest known theory: Kolmogorov 1941; Frisch, Turbulence (1995); shell models (Biferale 2003, Annu. Rev. Fluid
Mech. 35, 441). Reproduces the field; not UET-distinct. Why eps stays finite as nu -> 0 is not derived here: it is
an open problem tied to the Navier-Stokes Millennium question.
"""

from __future__ import annotations

import math

import numpy as np

A, B = 1.0, -0.5
C = -(A + B)
LAM = 2.0


def shells(N, k0=1.0):
    return k0 * LAM ** np.arange(N)


def nonlinear(u, k):
    N = len(u)
    kp = np.concatenate([[0.0, 0.0], k, [0.0, 0.0]])
    n = np.arange(N) + 2
    p = np.concatenate([[0.0, 0.0], u, [0.0, 0.0]]).astype(complex)
    return 1j * (A * kp[n + 1] * p[n + 2] * np.conj(p[n + 1])
                 + B * kp[n] * p[n + 1] * np.conj(p[n - 1])
                 - C * kp[n - 1] * p[n - 1] * p[n - 2])


def energy(u):
    return float(np.sum(np.abs(u) ** 2))


def helicity(u):
    return float(np.sum((A / C) ** np.arange(len(u)) * np.abs(u) ** 2))


def rhs(u, k, nu, f):
    return nonlinear(u, k) - nu * k * k * u + f


def budget(u, k, nu, f):
    """(dE/dt from the full right-hand side, injection - burn)."""
    dE = 2.0 * float(np.real(np.sum(np.conj(u) * rhs(u, k, nu, f))))
    return dE, 2.0 * float(np.real(np.sum(np.conj(f) * u))) - 2.0 * nu * float(np.sum(k * k * np.abs(u) ** 2))


def flux(u, k):
    return -np.cumsum(2.0 * np.real(np.conj(u) * nonlinear(u, k)))


def step(u, k, nu, f, dt):
    """Integrating-factor RK4 (viscosity exact, nonlinear and forcing by RK4)."""
    E1 = np.exp(-nu * k * k * dt / 2)
    E2 = E1 * E1
    g = lambda v: nonlinear(v, k) + f
    k1 = g(u)
    k2 = g(E1 * (u + dt / 2 * k1))
    k3 = g(E1 * u + dt / 2 * k2)
    k4 = g(E2 * u + dt * E1 * k3)
    return E2 * u + dt / 6 * (E2 * k1 + 2 * E1 * (k2 + k3) + k4)


def evolve(u, k, nu, f, dt, T):
    for _ in range(int(round(T / dt))):
        u = step(u, k, nu, f, dt)
    return u


def run(nu, N=16, T=300.0, dt=2e-3, f0=0.05 * (1 + 1j), seed=0):
    """Statistically steady averages: eps (burn), injection, spectrum <|u_n|^2>, flux <Pi_n>."""
    k = shells(N)
    f = np.zeros(N, complex)
    f[0] = f0
    rng = np.random.default_rng(seed)
    u = 0.1 * (rng.normal(size=N) + 1j * rng.normal(size=N)) * k ** (-1 / 3)
    steps = int(T / dt)
    eps = inj = 0.0
    spec = np.zeros(N)
    pi = np.zeros(N)
    cnt = 0
    for s in range(steps):
        u = step(u, k, nu, f, dt)
        if s > steps // 4:
            eps += 2 * nu * float(np.sum(k * k * np.abs(u) ** 2))
            inj += 2 * float(np.real(np.conj(f[0]) * u[0]))
            spec += np.abs(u) ** 2
            if s % 10 == 0:
                pi += flux(u, k)
                cnt += 1
    m = steps - steps // 4 - 1
    return {"nu": nu, "eps": eps / m, "injection": inj / m, "spectrum": spec / m, "flux": pi / cnt, "k": k}


def burn_peak(r):
    return int(np.argmax(r["nu"] * r["k"] ** 2 * r["spectrum"]))


def zeta2(r, lo=2, hi=9):
    """Slope of log2 <|u_n|^2> against n over shells lo..hi (whole period-3 windows)."""
    n = np.arange(lo, hi + 1)
    return -float(np.polyfit(n, np.log2(r["spectrum"][lo:hi + 1]), 1)[0])


def kolmogorov_scales(nu, eps):
    return {"eta": (nu**3 / eps) ** 0.25, "tau": (nu / eps) ** 0.5, "u": (nu * eps) ** 0.25}


def example_air(eps=1e-3, nu=1.5e-5, L=100.0) -> dict:
    """Surface-layer air [AI choice of typical values]: eps 1e-3 W/kg, nu 1.5e-5 m^2/s, eddies of 100 m."""
    s = kolmogorov_scales(nu, eps)
    return {**s, "dof": (L / s["eta"]) ** 3}


if __name__ == "__main__":  # pragma: no cover
    for nu in (1e-3, 1e-4, 1e-5):
        r = run(nu)
        print(nu, r["eps"], r["injection"], burn_peak(r), zeta2(r))
    print(example_air())
