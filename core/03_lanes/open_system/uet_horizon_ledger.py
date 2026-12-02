"""Wave TB1 (topic 0.13): do the burn of layer 2 and the area of space share one entropy ledger?

Question (AUTHOR_PROPOSITION items 2, 7, 8; topic 0.13; SYNTHESIS_AUDIT part 7): layer 2 says an open system burns
free energy at P = T sigma into its environment. If the environment is a causal horizon, is that burn the same
account as the horizon area, so that layer 1 and layer 2 join without the response scalar psi?

Established models used (the field already has every piece; this wave shows that UET layer 2 composes with them):
- free energy relative to the bath is T times relative entropy, and its decrease is the generalised second law for a
  quasistatic horizon: Sorkin 1997; Casini 2008 (arXiv 0804.2182) eqs. 17-28;
- a uniformly accelerated oscillator coupled to a massless scalar field is a damped oscillator driven by the vacuum:
  Unruh 1976; Raine, Sciama and Grove 1991 (titles and abstracts only); Lin and Hu 2006 (gr-qc/0610024, action and
  equation of motion read);
- heat through a horizon and its area: Raychaudhuri equation plus the Einstein equation, delta A / 4 G = 2 pi K with K
  the boost energy (Jacobson 1995, gr-qc/9504004, which runs the same steps backwards to obtain the Einstein
  equation); shear gives an entropy production with viscosity 1 / 16 pi G (Eling, Guedens and Jacobson 2006,
  gr-qc/0602001; Hartle and Hawking).

Units hbar = c = k_B = 1. The oscillator has unit mass, frequency Omega and coupling lam x phi.

Results [AI derivation; checked in core/05_tests/physics/test_horizon_ledger.py]
1. The bath of layer 2 exists in empty space. On the trajectory t = sinh(a s)/a, x = cosh(a s)/a the Minkowski vacuum
   gives the response G(w) = (w / 2 pi) / (exp(2 pi w / a) - 1): KMS at T = a / 2 pi, and G(-w) - G(w) = w / 2 pi is
   ohmic for every a. The ohmic Caldeira-Leggett bath that wave A3 assumed is this one, with gamma = lam^2 / (4 pi)
   independent of a (weak coupling, rotating wave: dn/dt = -gamma (n - N), alpha decays at gamma / 2).
2. For a displaced thermal state (n, alpha), with F = T S(rho || rho_T) as in wave B7,
       -dF/dt = P = T sigma = gamma [ Omega |alpha|^2 + (n - N)(Omega - T ln((n + 1)/n)) ] >= 0,
   whose classical limit is the B7 burn power averaged over a period.
3. Boost energy of the heat: K = Q / a. Raychaudhuri with the teleological condition theta -> 0 gives
   delta A / 4 G = 2 pi K = Q / T, with a relative correction of first order in G. Hence one ledger:
       sigma = d/dt ( S_sys + A / 4 G ),     P = T sigma,     and over a process
       S(rho_0 || rho_T) - S(rho_t || rho_T) = Delta S_sys + Delta A / 4 G.
   No psi enters: the environment is the causal structure, its temperature is fixed by the trajectory.

Where it fails (the conditions on item 8)
F1. Area counts heat, not burn: Delta A / 4 G = Q / T = sigma t - Delta S_sys. Two states with the same energy and
    different entropy give the same area. The reversed-Landauer count P / (T ln 2) equals the area count only when
    the entropy of the system does not change (a coherent state). For a system colder than T the area falls while
    P > 0 (a quantum flux of negative energy through the horizon).
F2. The temperature must be the horizon's. Heat Q dumped in an ordinary bath at T_b, at distance l from a Rindler
    horizon, gives 2 pi Q l of area entropy against Q / T_b in the bath. They agree only at
    l_T = hbar c / (2 pi k T_b); elsewhere area / bath = l / l_T. So an everyday burn has no unique area count:
    it depends on which horizon is drawn, and the area side is larger whenever l > l_T.
F3. The horizon must be large: for a Schwarzschild hole Delta S = (Q / T)(1 + Q / 2 M) exactly.
F4. Shear is a separate term: Delta A / 4 G = 2 pi (K + K_sigma), K_sigma = (1 / 8 pi G) int lam sigma^2 dlam dA, the
    horizon's own viscous burn 2 eta sigma^2 with eta = 1 / 16 pi G. It is not produced by the layer-2 system.

What this does not give: the Einstein equation is used, not derived (Jacobson's route assumes the area law); no value
of G or Lambda; ordinary dissipative structures (stars, cells) are not covered, by F2; layer 3 is untouched; the work
done by the agent that keeps the detector accelerated, and the radiation reaction of the late-time state, are not
modelled; all heat is assumed to cross the future horizon. Mapping of the layer-2 environment to a horizon: AI choice,
from the sources above. Not UET-distinct.
"""

from __future__ import annotations

from math import log, pi

import numpy as np
from scipy.integrate import quad, solve_ivp

HBAR = 1.054571817e-34  # J s (exact SI)
C_LIGHT = 299792458.0  # m/s (exact SI)
K_B = 1.380649e-23  # J/K (exact SI)


# 1. the vacuum seen on an accelerated trajectory
def trajectory(s, a: float):
    """Minkowski (t, x) at proper time s (complex s allowed)."""
    return np.sinh(a * s) / a, np.cosh(a * s) / a


def wightman_minkowski(dt, dx):
    """<phi phi> of the massless scalar vacuum in 3 + 1 dimensions."""
    return -1.0 / (4.0 * pi**2 * (dt * dt - dx * dx))


def response_numeric(w: float, a: float) -> float:
    """int ds e^{-i w s} <phi(s) phi(0)> along the trajectory, on the contour s -> s - i pi / a (inside the
    analyticity strip, below the s - i epsilon pole), where the integrand is smooth."""

    def integrand(u):
        s = u - 1j * pi / a
        (t1, x1), (t0, x0) = trajectory(0.5 * s, a), trajectory(-0.5 * s, a)  # stationary: only s matters
        return (np.exp(-1j * w * s) * wightman_minkowski(t1 - t0, x1 - x0)).real

    return 2.0 * quad(integrand, 0.0, 50.0 / a, epsabs=1e-15, epsrel=1e-10, limit=400)[0]


def response(w: float, a: float) -> float:
    return w / (2.0 * pi) / np.expm1(2.0 * pi * w / a)


def unruh_temperature(a: float) -> float:
    return a / (2.0 * pi)


def damping_rate(lam: float, omega: float, a: float) -> float:
    """Energy damping rate of x'' + gamma x' + ..., from the commutator part of the response."""
    return lam**2 * (response(-omega, a) - response(omega, a)) / (2.0 * omega)


# 2. layer 2 on the accelerated oscillator
def occupation(omega: float, temperature: float) -> float:
    return 1.0 / np.expm1(omega / temperature)


def entropy(n):
    n = np.asarray(n, dtype=float)
    return (n + 1.0) * np.log1p(n) - n * np.log(n)


def energy(n, alpha2, omega: float):
    return omega * (n + alpha2)


def relative_entropy(n, alpha2, omega: float, temperature: float):
    """S(rho || rho_T) = (F - F_T) / T of the displaced thermal state."""
    log_z = -np.log(-np.expm1(-omega / temperature))
    return energy(n, alpha2, omega) / temperature - entropy(n) + log_z


def evolve(n0: float, alpha20: float, gamma: float, n_bath: float, t):
    f = np.exp(-gamma * np.asarray(t, dtype=float))
    return n_bath + (n0 - n_bath) * f, alpha20 * f


def burn_power(n, alpha2, omega: float, gamma: float, temperature: float):
    """P = T sigma (result 2)."""
    big_n = occupation(omega, temperature)
    return gamma * (omega * alpha2 + (n - big_n) * (omega - temperature * np.log1p(1.0 / n)))


# 3. the horizon
def boost_energy(heat: float, a: float) -> float:
    """Energy at proper acceleration a in units of the boost generator with surface gravity 1."""
    return heat / a


def area_growth(newton_g: float, flux, shear2, lam_end: float, tol: float = 1e-11) -> float:
    """Fractional area growth of a horizon generator from lam = 0 (bifurcation) to lam_end, from the full Raychaudhuri
    equation theta' = -theta^2/2 - sigma^2 - 8 pi G T_kk with theta = 0 at lam_end (integrated backwards)."""

    def rhs(lam, y):
        theta = y[0]
        return [-0.5 * theta * theta - shear2(lam) - 8.0 * pi * newton_g * flux(lam), theta]

    sol = solve_ivp(rhs, (lam_end, 0.0), [0.0, 0.0], method="DOP853", rtol=tol, atol=tol * 1e-9,
                    max_step=lam_end / 400.0)
    return float(np.expm1(-sol.y[1, -1]))


def flux_boost_energy(flux, lam_end: float) -> float:
    """int lam T_kk dlam per unit area."""
    return quad(lambda x: x * flux(x), 0.0, lam_end, epsabs=1e-14, epsrel=1e-12, limit=400)[0]


def area_entropy(newton_g: float, flux, shear2, lam_end: float) -> float:
    """Delta A / 4 G per unit initial area."""
    return area_growth(newton_g, flux, shear2, lam_end) / (4.0 * newton_g)


# 4. where it fails
def matching_distance(bath_temperature_kelvin: float) -> float:
    """l_T of F2 in metres."""
    return HBAR * C_LIGHT / (2.0 * pi * K_B * bath_temperature_kelvin)


def area_over_bath(distance: float, bath_temperature_kelvin: float) -> float:
    return distance / matching_distance(bath_temperature_kelvin)


def schwarzschild_entropy(mass: float, newton_g: float = 1.0) -> float:
    return 4.0 * pi * newton_g * mass**2


def schwarzschild_temperature(mass: float, newton_g: float = 1.0) -> float:
    return 1.0 / (8.0 * pi * newton_g * mass)


def bits(value: float) -> float:
    return value / log(2.0)
