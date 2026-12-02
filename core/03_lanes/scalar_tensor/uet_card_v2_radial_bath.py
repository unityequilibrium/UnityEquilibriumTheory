"""Card v2 layer 2 on the heavy radial mode: friction, KMS and burn rate in a thermal bath (wave V2-L2R)

Question: the author chose (2026-11-29) the heavy radial mode r of chi as the Card v2 mode of the layer 2-3 lane, after
wave V2-L2 showed that a matter bath cannot damp the dilaton. Which bath does the v2 action give r, at what rate does r
burn its energy in it, and does the v1 layer-2 structure (KMS, detailed balance, P = Gamma E; C_L2_FROM_ACTION,
C_L2_SECOND_LAW) carry over?

Setup [AI derivation; checked in core/05_tests/physics/test_card_v2_radial_bath.py]. Decoupling limit X0 << F0 of
wave V2-GB, where the canonical r has two cubic vertices from the action:
  - Goldstones: L > g r (d theta)^2 with g f -> 1 (V2-GB result 2), width at T = 0 Gamma_th = g^2 m^3 / (32 pi);
  - visible fermions with a degree-1 mass m_f = y |chi| (n = 1, V2-GB result 3): L > -g_f r psibar psi with
    g_f = R g m_f and R = 1, width Gamma_f = N g_f^2 m (1 - 4 m_f^2 / m^2)^(3/2) / (8 pi) (N colours).
The bath is a gas of these quanta at temperature T (AI model: free, in equilibrium, no chemical potential).
1. Wightman functions. For r with energy E and momentum p decaying into a pair (s = +1 bosons, s = -1 fermions) the
   one-loop Wightman functions are phase-space averages of (1 + s n1)(1 + s n2) and n1 n2, with E1 + E2 = E, so
       Pi> / Pi< = exp(E / T)   (KMS) pointwise, and
       Gamma(E, p, T) = Gamma0 (m / E) < 1 + s n(E1) + s n(E - E1) >,
   where E1 is uniform on [E-, E+], E+- = (E +- p v) / 2, v the product speed in the r rest frame.
2. Closed form (second route, Weldon 1983): < . > = 1 + (2 T / (p v)) ln[(1 - s e^(-E+/T)) / (1 - s e^(-E-/T))].
   At rest: Goldstones give coth(m / 4T) (stimulated emission: the burn is faster in a hot bath, about 4 T / m times
   when T >> m); fermions give tanh(m / 4T) (Pauli blocking: slower, about m / 4T times).
3. Detailed balance. The occupation N of an r mode obeys dN/dt = [Pi< (1 + N) - Pi> N] / (2E), whose fixed point is
   the Bose-Einstein n(E) exactly; a coherent mode (N >> 1) loses energy at P = Gamma E, as in v1 (C_L2_SECOND_LAW).
4. Low frequency (q = 0, r driven at omega below its mass, massless products): Gamma(omega) / omega^2 -> constant,
   g^2 T / (8 pi) for Goldstones and N g_f'^2 / (32 pi T) for massless fermions (g_f' the Yukawa vertex): the spectral
   function is super-ohmic, so a slow homogeneous drive of r feels no friction (gamma(omega -> 0) = 0). The burn of r
   is resonant (near omega = m_r), unlike v1's ohmic friction of phi, which came from Landau damping off a massive chi
   bath at spacelike momenta. The spacelike (Landau) part for r is not computed here.
5. Branching in a bath. Gamma_th / Gamma_f = [m^2 / (4 N R^2 m_f^2 (1 - 4 m_f^2 / m^2)^(3/2))] coth(m/4T) / tanh(m/4T):
   a hot bath shifts r's burn further into the Goldstones (V2-GB found it dominant already at T = 0).
   Under the author's choice of Card v2 section 11 item 7 (r a separate scalar mixing with the Higgs at angle theta),
   r reaches visible fermions only through the mixing, g_f = sin(theta) m_f / v_h, which is the same formula with
   R = sin(theta) rho0 / v_h (AI derivation, tree level); results 1-4 do not depend on R.
Lane reading (AI interpretation): with r as the layer-2/3 mode, the layer-2 laws hold (KMS, hot-to-cold, P = Gamma E)
with a burn rate set by m_r^3 / rho0^2, and most of the burned energy goes into Goldstones (dark radiation), not into
visible matter, unless r is a separate scalar that mixes with the Higgs (Card v2 section 11 item 7).
Nearest known theory: thermal widths of a scalar in a plasma (Weldon 1983; Bose enhancement and Pauli blocking), Higgs
portal dark radiation. Not UET-distinct.
Not done here: Landau damping at spacelike momenta, mixing with the Higgs, the bath's own back-reaction and loops.
"""

from __future__ import annotations

import math

import numpy as np

_NODES, _WEIGHTS = np.polynomial.legendre.leggauss(200)


def occupation(E, T: float, s: int):
    """Bose-Einstein (s = +1) or Fermi-Dirac (s = -1)."""
    x = np.minimum(np.asarray(E, dtype=float) / T, 700.0)       # e^-700 is below double precision anyway
    return 1.0 / np.expm1(x) if s == 1 else 1.0 / (np.exp(x) + 1.0)


def _energies(E: float, p: float, v: float):
    lo, hi = 0.5 * (E - p * v), 0.5 * (E + p * v)
    return lo, hi


def _average(f, E: float, p: float, v: float) -> float:
    lo, hi = _energies(E, p, v)
    if hi - lo < 1e-14 * E:
        return float(f(np.array([0.5 * E]))[0])
    x = 0.5 * (hi - lo) * _NODES + 0.5 * (hi + lo)
    return float(0.5 * np.sum(_WEIGHTS * f(x)))


def wightman_greater(E: float, p: float, T: float, s: int, v: float = 1.0) -> float:
    return _average(lambda e1: (1 + s * occupation(e1, T, s)) * (1 + s * occupation(E - e1, T, s)), E, p, v)


def wightman_lesser(E: float, p: float, T: float, s: int, v: float = 1.0) -> float:
    return _average(lambda e1: occupation(e1, T, s) * occupation(E - e1, T, s), E, p, v)


def thermal_factor(E: float, p: float, T: float, s: int, v: float = 1.0) -> float:
    """< 1 + s n1 + s n2 > by quadrature (result 1)."""
    return _average(lambda e1: 1 + s * occupation(e1, T, s) + s * occupation(E - e1, T, s), E, p, v)


def thermal_factor_closed(E: float, p: float, T: float, s: int, v: float = 1.0) -> float:
    """Weldon's closed form (result 2); p -> 0 limit handled separately."""
    lo, hi = _energies(E, p, v)
    if p * v < 1e-12 * E:
        return 1.0 + 2.0 * s * float(occupation(0.5 * E, T, s))
    return 1.0 + (2.0 * T / (p * v)) * math.log((1.0 - s * math.exp(-hi / T)) / (1.0 - s * math.exp(-lo / T)))


def width(gamma0: float, m: float, p: float, T: float, s: int, v: float = 1.0) -> float:
    E = math.hypot(m, p)
    return gamma0 * (m / E) * thermal_factor(E, p, T, s, v)


def relax_occupation(gamma_ratio_greater: float, gamma_ratio_lesser: float, N0: float, t_end: float, dt: float) -> float:
    """dN/dt = Pi< (1 + N) - Pi> N (rates in units of 1 / (2E)); RK4."""
    f = lambda N: gamma_ratio_lesser * (1 + N) - gamma_ratio_greater * N  # noqa: E731
    N = N0
    for _ in range(int(round(t_end / dt))):
        k1 = f(N); k2 = f(N + dt / 2 * k1); k3 = f(N + dt / 2 * k2); k4 = f(N + dt * k3)  # noqa: E702
        N += dt / 6 * (k1 + 2 * k2 + 2 * k3 + k4)
    return N


def gamma0_goldstones(g: float, m: float) -> float:
    return g * g * m**3 / (32.0 * math.pi)


def gamma0_fermions(g_f: float, m: float, m_f: float, N: int = 1) -> float:
    beta = 1.0 - 4.0 * m_f * m_f / (m * m)
    return N * g_f * g_f * m * beta**1.5 / (8.0 * math.pi) if beta > 0 else 0.0


def offshell_width_goldstones(omega: float, T: float, g: float) -> float:
    """q = 0 drive at omega (massless Goldstones): g^2 omega^3 coth(omega / 4T) / (32 pi)."""
    return gamma0_goldstones(g, omega) * thermal_factor(omega, 0.0, T, 1)


def offshell_width_fermions(omega: float, T: float, y: float, N: int = 1) -> float:
    """q = 0 drive at omega (massless fermions): N y^2 omega tanh(omega / 4T) / (8 pi)."""
    return gamma0_fermions(y, omega, 0.0, N) * thermal_factor(omega, 0.0, T, -1)


def branching_ratio_in_bath(m: float, m_f: float, T: float, R: float = 1.0, N: int = 1) -> float:
    """Gamma_th / Gamma_f at rest in a bath (result 5); g cancels (g_f = R g m_f)."""
    beta = 1.0 - 4.0 * m_f * m_f / (m * m)
    v = math.sqrt(beta)
    return (gamma0_goldstones(1.0, m) * thermal_factor(m, 0.0, T, 1)) / (
        gamma0_fermions(R * m_f, m, m_f, N) * thermal_factor(m, 0.0, T, -1, v))
