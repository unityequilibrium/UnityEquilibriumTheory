"""Wave H1 (topic 0.10): the parent action's matter sector as a fluid, and the body force from psi.

Question (topic 0.10 research design 2026-12-10, author 'Physics OK, start H1'): what fluid does the parent
action's matter chi give at long wavelengths, and what does psi add to the Navier-Stokes equations?

Canonical matter sector (core/theory_card.json, variable_map):
    L > -1/2 (d chi_A)^2 - 1/2 m^2 |chi|^2 - lam/4 |chi|^4 + 1/2 g_c psi |chi|^2,  chi_A an O(2) doublet,
so psi shifts the matter mass: m_eff^2 = m^2 - g_c psi.

[AI derivation; core/05_tests/physics/test_fluid_from_action.py]
1. Free thermal chi gas (lam -> 0; collisions only make it local-equilibrium, H3 computes the rate):
       p(T, mu, m) = -T sum_+- int d^3k/(2 pi)^3 ln(1 - exp(-(E -+ mu)/T)),  E = sqrt(k^2 + m^2),
   with net O(2) charge n = dp/dmu (the conserved chi number, C_NOETHER_COVERAGE), s = dp/dT, e = Ts + mu n - p.
2. Exchange (C_EXCHANGE_DERIVED): d_mu T^mu_nu = (1/2) g_c <|chi|^2> d_nu psi with the thermal
       <|chi|^2> = sum_+- int d^3k/(2 pi)^3 n_B(E -+ mu)/E,
   and the identity dp/d(m^2)|_(T,mu) = -<|chi|^2>/2, so the force density is f = -(dp/dm^2) g_c grad psi
   = (dp/dm^2) grad m_eff^2. Non-relativistic limit: <|chi|^2> -> n/m and f -> -n grad m_eff:
   each particle is pushed down the gradient of its own mass.
3. At long wavelengths the conserved T^mu_nu and charge current give first-order hydrodynamics (Landau frame);
   the non-relativistic limit is Navier-Stokes with one extra body force:
       rho (d_t u + u.grad u) = -grad p + div tau + rho g - n grad m_eff(psi),
       tau = eta (grad u + grad u^T - 2/3 I div u) + zeta I div u,
   dissipation 2 eta S_0:S_0 + zeta (div u)^2 >= 0 (the layer-2 burn, wave H2).
4. Size: for chi = nucleon the psi force is at most alpha = 5.1e-12 of gravity (T016, MICROSCOPE), so laboratory
   Navier-Stokes is unchanged.

Nearest known theory: relativistic kinetic theory and hydrodynamics of a scalar gas (Landau-Lifshitz Fluid
Mechanics; Kovtun 2012, J. Phys. A 45 473001); the psi term is the chameleon / varying-mass force on a fluid.
Not UET-distinct. The action does NOT fix eta and zeta of a real liquid (wave H3 does the dilute chi gas only).
"""

from __future__ import annotations

import math

import numpy as np
from scipy.integrate import quad

ALPHA_T016 = 5.1e-12  # MICROSCOPE bound on the portal strength relative to gravity (T016, L2)


def _energy(k, m):
    return math.sqrt(k * k + m * m)


def _nb(x):
    return 0.0 if x > 700.0 else 1.0 / math.expm1(x)


def _int(fn, T, m):
    kmax = math.sqrt((m + 60.0 * T) ** 2 - m * m)
    return quad(fn, 0.0, kmax, limit=400, epsabs=0.0, epsrel=1e-10)[0] / (2.0 * math.pi**2)


def pressure(T, mu, m):
    """Pressure of the free O(2) gas (particles and antiparticles), |mu| < m."""
    def f(k):
        E = _energy(k, m)
        return k * k * (math.log1p(-math.exp(-(E - mu) / T)) + math.log1p(-math.exp(-min((E + mu) / T, 700.0))))
    return -T * _int(f, T, m)


def chi2(T, mu, m):
    """Thermal <|chi|^2> = sum int n_B / E (normal ordered)."""
    def f(k):
        E = _energy(k, m)
        return k * k * (_nb((E - mu) / T) + _nb((E + mu) / T)) / E
    return _int(f, T, m)


def charge(T, mu, m):
    def f(k):
        E = _energy(k, m)
        return k * k * (_nb((E - mu) / T) - _nb((E + mu) / T))
    return _int(f, T, m)


def energy_density(T, mu, m):
    def f(k):
        E = _energy(k, m)
        return k * k * E * (_nb((E - mu) / T) + _nb((E + mu) / T))
    return _int(f, T, m)


def entropy(T, mu, m):
    return (energy_density(T, mu, m) + pressure(T, mu, m) - mu * charge(T, mu, m)) / T


def force_density(T, mu, m, g_c, grad_psi):
    """Exchange force on the fluid: (1/2) g_c <|chi|^2> grad psi."""
    return 0.5 * g_c * chi2(T, mu, m) * np.asarray(grad_psi, dtype=float)


def m_eff(m, g_c, psi):
    return math.sqrt(m * m - g_c * psi)


def sound_speed2(T, mu, m, h=1e-4):
    """c_s^2 = dp/de along constant s/n, by central differences in (T, mu)."""
    def state(t, u):
        return pressure(t, u, m), energy_density(t, u, m), entropy(t, u, m), charge(t, u, m)
    dT, dmu = h * T, h * T
    pT1, eT1, sT1, nT1 = state(T + dT, mu)
    pT0, eT0, sT0, nT0 = state(T - dT, mu)
    pm1, em1, sm1, nm1 = state(T, mu + dmu)
    pm0, em0, sm0, nm0 = state(T, mu - dmu)
    x_T = (sT1 / nT1 - sT0 / nT0) / (2 * dT)
    x_m = (sm1 / nm1 - sm0 / nm0) / (2 * dmu)
    p_T, p_m = (pT1 - pT0) / (2 * dT), (pm1 - pm0) / (2 * dmu)
    e_T, e_m = (eT1 - eT0) / (2 * dT), (em1 - em0) / (2 * dmu)
    a, b = x_m, -x_T  # direction keeping s/n fixed
    return (p_T * a + p_m * b) / (e_T * a + e_m * b)


# ---- non-relativistic Navier-Stokes with the psi body force ----

def viscous_stress(grad_u, eta, zeta):
    G = np.asarray(grad_u, dtype=float)
    d = np.trace(G)
    return eta * (G + G.T - 2.0 / 3.0 * d * np.eye(3)) + zeta * d * np.eye(3)


def dissipation(grad_u, eta, zeta):
    """Burn per volume tau : grad u (>= 0 for eta, zeta >= 0)."""
    G = np.asarray(grad_u, dtype=float)
    return float(np.sum(viscous_stress(G, eta, zeta) * G))


def linear_modes(k_vec, rho, c, eta, zeta, U=(0.0, 0.0, 0.0)):
    """Frequencies of small plane waves exp(i(k.x - w t)) on a uniform state moving at U (isentropic, no heat flow)."""
    k = np.asarray(k_vec, dtype=float)
    U = np.asarray(U, dtype=float)
    kk = float(k @ k)
    # state (drho, u1, u2, u3): -i w X = A X
    A = np.zeros((4, 4), dtype=complex)
    A[0, 1:] = -1j * rho * k
    A[1:, 0] = -1j * c * c * k / rho
    visc = -(eta * kk * np.eye(3) + (zeta + eta / 3.0) * np.outer(k, k)) / rho
    A[1:, 1:] = visc
    A -= 1j * (k @ U) * np.eye(4)
    return np.sort_complex(1j * np.linalg.eigvals(A))


def hydrostatic_profile(x, T, m_eff_of_x, n0, steps):
    """Isothermal dilute fluid at rest in a mass gradient: d(nT)/dx = -n dm_eff/dx (RK4 on ln n)."""
    xs = np.linspace(x[0], x[1], steps + 1)
    h = xs[1] - xs[0]
    ln_n = math.log(n0)

    def rhs(xv):
        e = 1e-6
        return -(m_eff_of_x(xv + e) - m_eff_of_x(xv - e)) / (2 * e) / T

    for xv in xs[:-1]:
        k1 = rhs(xv)
        k2 = rhs(xv + h / 2)
        k4 = rhs(xv + h)
        ln_n += h * (k1 + 4 * k2 + k4) / 6.0
    return math.exp(ln_n)


def report() -> dict:
    T, m = 0.01, 1.0
    mu = m - 5 * T
    n = charge(T, mu, m)
    return {"p_over_nT_nonrel": pressure(T, mu, m) / (n * T),
            "m_chi2_over_n_nonrel": m * chi2(T, mu, m) / n,
            "cs2_over_5T_3m": sound_speed2(T, mu, m) / (5 * T / (3 * m)),
            "psi_force_over_gravity_max": ALPHA_T016}


if __name__ == "__main__":  # pragma: no cover
    print(report())
