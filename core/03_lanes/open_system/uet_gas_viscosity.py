"""Wave H3 (topic 0.10): the viscosity of a gas of chi atoms, from the parent action's own self-interaction.

Question (author 2026-12-10, 'chi = gas atom'): with chi the atom of a dilute gas, the action's only atom-atom
force is the contact term lam/4 |chi|^4. What viscosity does it give, and where does that hold?

Physics (plain): viscosity is momentum carried across layers by atoms between collisions; fewer collisions
(smaller cross-section) means more viscosity. The contact term scatters only in the s-wave with scattering length
a = lam / (8 pi m) (SI-1, C_SI1_PARENT_ACTION_SI). Its cross-section for identical bosons is 8 pi a^2 at low
energy and is capped by unitarity, 8 pi / k^2, when k a > 1. Real atoms also have a finite-size repulsion that
scatters in higher partial waves at room temperature; the contact term does not have that.

[AI derivation; core/05_tests/physics/test_gas_viscosity.py]
1. Chapman-Enskog first approximation (Chapman and Cowling; Hirschfelder, Curtiss and Bird):
       eta = (5/8) k_B T / Omega22,  Omega22 = sqrt(k_B T/(2 pi mu)) int exp(-g^2) g^7 Q2 dg,
       Q2 = 2 pi int (1 - cos^2 chi) (dsigma/dOmega) sin chi dchi,  mu = m/2.
   Hard spheres give eta = (5/16) sqrt(pi m k_B T)/(pi d^2) (known limit).
2. Contact bosons, dsigma/dOmega = 2 a^2/(1 + k^2 a^2) (symmetrised, half-sphere counting), k = mu v / hbar:
       k a << 1:  eta = 5 sqrt(m k_B T) / (128 sqrt(pi) a^2);
       k a >> 1:  eta = 15 (m k_B T)^(3/2) / (128 sqrt(pi) hbar^2)  (unitary, independent of a).
3. Size [recall, not confronted]: for helium-4 (a about 100 Angstrom) the gas is near unitary already at 1 mK;
   the unitary formula gives about 1.3e-6 Pa s at 4 K, and 8.5e-4 Pa s at 300 K against a measured value
   near 2e-5 Pa s: at room temperature the contact term misses the atoms' size by a factor of about 40.
   So 'chi = gas atom' with the action's W(|chi|^2) describes cold s-wave gases only; ordinary gases need a
   finite-range chi-chi interaction the action does not have.

Nearest known theory: kinetic theory of dilute gases; Bose-gas transport (e.g. Nikuni and Griffin 1998).
Not UET-distinct. A Test Card with measured low-temperature helium viscosity would be the confrontation.
"""

from __future__ import annotations

import math

from scipy.integrate import quad

HBAR = 1.054571817e-34
K_B = 1.380649e-23
M_HE4 = 6.6464731e-27  # kg
A_HE4 = 1.0e-8  # m, He-He scattering length about 100 Angstrom (Grisenti et al. 2000, as in T015) [recall]


def q2_isotropic(D):
    """Q2 for an angle-independent dsigma/dOmega = D."""
    return 2.0 * math.pi * D * 4.0 / 3.0


def q2_numeric(dsdo):
    return 2.0 * math.pi * quad(lambda c: (1.0 - math.cos(c) ** 2) * dsdo(c) * math.sin(c), 0.0, math.pi,
                                epsrel=1e-12)[0]


def viscosity(m, T, q2_of_g, numeric=False, hbar=HBAR, kB=K_B):
    """Chapman-Enskog eta for cross-section Q2(relative speed v)."""
    mu = m / 2.0
    vscale = math.sqrt(2.0 * kB * T / mu)
    integ = quad(lambda g: math.exp(-g * g) * g**7 * q2_of_g(g * vscale), 0.0, 12.0, epsrel=1e-12, limit=200)[0]
    omega22 = math.sqrt(kB * T / (2.0 * math.pi * mu)) * integ
    return 5.0 / 8.0 * kB * T / omega22


def eta_hard_sphere(m, T, d, kB=K_B):
    return viscosity(m, T, lambda v: q2_isotropic(d * d / 4.0), kB=kB)


def eta_contact(m, T, a, hbar=HBAR, kB=K_B):
    mu = m / 2.0
    return viscosity(m, T, lambda v: q2_isotropic(2.0 * a * a / (1.0 + (mu * v * a / hbar) ** 2)), hbar=hbar, kB=kB)


def eta_contact_low(m, T, a, kB=K_B):
    return 5.0 * math.sqrt(m * kB * T) / (128.0 * math.sqrt(math.pi) * a * a)


def eta_unitary(m, T, hbar=HBAR, kB=K_B):
    return 15.0 * (m * kB * T) ** 1.5 / (128.0 * math.sqrt(math.pi) * hbar * hbar)


def scattering_length_from_lam(lam, m_eV):
    """a = lam / (8 pi m) in natural units (1/eV)."""
    return lam / (8.0 * math.pi * m_eV)


def helium_examples() -> dict:
    out = {}
    for T in (1e-6, 1e-3, 4.2, 300.0):
        mu = M_HE4 / 2
        k_th_a = mu * math.sqrt(2 * K_B * T / mu) * A_HE4 / HBAR
        out[T] = {"eta_Pa_s": eta_contact(M_HE4, T, A_HE4), "k_a": k_th_a}
    return out


if __name__ == "__main__":  # pragma: no cover
    print(helium_examples())
