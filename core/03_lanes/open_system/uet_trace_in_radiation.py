"""Wave VT1 (topic 0.12): where is the accumulated trace of energy use, in the vacuum or in the radiation?

Question (AUTHOR_PROPOSITION item 9 "the universe is not empty because encoded traces accumulate"; author 2026-11-10:
the trace may be a number or a potential difference; author 2026-11-22: the trace is not space; topic 0.12 asks whether
it makes the vacuum depend on history). Wave TB1 (C_HORIZON_LEDGER) left open where an ordinary structure's trace is
counted. Here the trace is the D of wave R3 (relative entropy from equilibrium), evaluated for the photon field.

Established models used
- vacuum route: in unimodular gravity the trace-free Einstein equation allows div T = J, dJ = 0, and then
  Lambda(t) = Lambda_0 + (8 pi G / c^4) int J, a record of energy NON-conservation (Josset, Perez and Sudarsky 2017,
  arXiv 1604.04183, read in full). Their CSL example is reproduced below as a known limit.
- Casimir forces are QED forces between charges and do not show that vacuum energy is real (Jaffe 2005,
  hep-th/0503158, read in full), so they cannot hold a history beyond that of the plates and of the photon field.
- radiation route: CMB spectral distortions and their thermalisation (Chluba 2016, arXiv 1603.02496; FIRAS limit
  |mu| < 9e-5, Fixsen et al. 1996, astro-ph/9605054; both read through page queries). The field has the physics;
  the relative-entropy reading of it is an AI composition with wave R3, not found in a short search, not claimed new.

Units hbar = c = k_B = 1; n(x) is the photon occupation, x = omega / T, two polarisations (density of modes
x^2 dx / pi^2 in units of T^3).

Results [AI derivation; checked in core/05_tests/physics/test_trace_in_radiation.py]
1. Vacuum: energy use that conserves energy writes exactly nothing on Lambda (J = 0). A joule is either in matter and
   radiation or in Lambda, never in both: Lambda would record only the part that goes missing.
2. Expansion does not fade the trace. D[n || nbar] per comoving volume, with nbar a blackbody that redshifts with the
   field, is exactly conserved under free streaming (the energy of the trace falls as 1/a, its nats do not).
3. Thermalisation erases it. For the trace left by a small relative energy release eps in the mu era (photon number
   conserved), mu = 1.4006 eps and, against the blackbody of equal energy,
       D per photon = 0.26773 mu^2,   Q/T per photon = 2.7012 eps,
   so the surviving fraction of the reversed-Landauer count is r = D / (Q/T) = 0.1945 eps; for a y
   distortion (eps = 4 y) r = 0.550 eps. The count is first order in the release, the
   record second order: a trace written into a bath much larger than itself is almost all heat. This is a law for the
   readable fraction r of stress test 11, for this channel, as an upper limit for any reader.
4. Fading law: mu survives as J = exp(-(z / z_th)^(5/2)), so D survives as J^2; half of the record is lost above
   z = z_th (ln 2 / 2)^(2/5) = 0.655 z_th. Well before that the photon field keeps only its
   temperature.
5. A dilute late trace is nearly all record: for a diluted blackbody (dilution w, temperature T_s >> T_0) against a
   bath at T_0 the distinguishability is 1 - (T_0 / T_s) s(w) / 2.7012 of E / T_0, s = entropy per photon.

What this does not give: the value of Lambda or why it is small; records in neutrinos, gravitational waves, nuclear
abundances and matter; what any actual reader can read (r is an upper limit); no new force; layer 3 is not used.
Reference state = blackbody of equal energy: AI choice (it is the one that minimises D, the entropy still to be made).
Not UET-distinct.
"""

from __future__ import annotations

from math import exp, log, pi

import numpy as np
from scipy.integrate import quad
from scipy.optimize import brentq
from scipy.special import zeta

C_LIGHT = 299792458.0
MPC = 3.0856775814913673e22
N_PLANCK = 2.0 * zeta(3) / pi**2  # photons per T^3
RHO_PLANCK = pi**2 / 15.0  # energy per T^4
X_MAX = 60.0


# 1. vacuum route ------------------------------------------------------------------------------------------------------
def lambda_shift(current, t0: float, t1: float, eight_pi_g_over_c4: float) -> float:
    """Delta Lambda = (8 pi G / c^4) int J dt for a homogeneous energy-violation current J(t)."""
    return eight_pi_g_over_c4 * quad(current, t0, t1, limit=400)[0]


def csl_lambda_shift(xi: float, h0_km_s_mpc: float, omega_b: float, omega_m: float, omega_r: float, omega_l: float,
                     z_start: float) -> float:
    """Josset et al. eqs. 9 and 11, J = -xi rho_b dt, integrated numerically: -(3 Omega_b H0 xi / c^2) int da / (a^4 E)."""
    h0 = h0_km_s_mpc * 1e3 / MPC

    def integrand(u):  # u = ln a
        a = exp(u)
        e = np.sqrt(omega_r / a**4 + omega_m / a**3 + omega_l)
        return a**-3 / e

    value = quad(integrand, -log(1.0 + z_start), 0.0, epsabs=0.0, epsrel=1e-11, limit=1000)[0]
    return -3.0 * omega_b * h0 * xi / C_LIGHT**2 * value


def exchange_residual(burn: float, matter: float, radiation: float, hubble: float) -> tuple[float, float]:
    """Rates of matter and radiation energy density when matter burns into radiation, and the resulting J (zero)."""
    d_matter = -3.0 * hubble * matter - burn
    d_radiation = -4.0 * hubble * radiation + burn
    current = (d_matter + 3.0 * hubble * matter) + (d_radiation + 4.0 * hubble * radiation)
    return d_matter + d_radiation, current


# 2. radiation route ---------------------------------------------------------------------------------------------------
def planck(x, scale: float = 1.0):
    """Occupation of a blackbody at temperature scale * T."""
    return 1.0 / np.expm1(np.asarray(x) / scale)


def bose_einstein(x, mu: float, scale: float = 1.0):
    return 1.0 / np.expm1(np.asarray(x) / scale + mu)


def y_occupation(x, y: float):
    x = np.asarray(x)
    n = planck(x)
    return n + y * x * n * (1.0 + n) * (x / np.tanh(0.5 * x) - 4.0)


def integral(f, power: int) -> float:
    return sum(quad(lambda x: x**power * f(x), a, b, epsabs=0.0, epsrel=1e-12, limit=400)[0]
               for a, b in ((1e-9, 1.0), (1.0, 10.0), (10.0, X_MAX)))


def number(n) -> float:
    return integral(n, 2) / pi**2


def energy(n) -> float:
    return integral(n, 3) / pi**2


def entropy(n) -> float:
    return integral(lambda x: (1 + n(x)) * np.log1p(n(x)) - n(x) * np.log(n(x)), 2) / pi**2


def relative_entropy(n, nbar) -> float:
    """D[n || nbar] >= 0 in nats per T^3 (product of Gaussian mode states)."""
    def d(x):
        a, b = n(x), nbar(x)
        return a * np.log(a / b) - (1 + a) * (np.log1p(a) - np.log1p(b))
    return integral(d, 2) / pi**2


def equal_energy_blackbody(n) -> float:
    """Temperature (in units of T) of the blackbody with the energy of n."""
    return (energy(n) / RHO_PLANCK) ** 0.25


def moment(k: int) -> float:
    """int x^k n (1 + n) dx = k Gamma(k) zeta(k) for the Planck occupation."""
    gamma_k = float(np.prod(np.arange(1, k)))
    return k * gamma_k * zeta(k)


def mu_per_release() -> float:
    """mu / eps at fixed photon number (first order)."""
    i2, i3, i4 = moment(2), moment(3), moment(4)
    return (pi**4 / 15.0) / (i2 * i4 / i3 - i3)


def record_per_photon_mu() -> float:
    """D per photon / mu^2 against the equal-energy blackbody (second order)."""
    i2, i3, i4 = moment(2), moment(3), moment(4)
    return 0.5 * (i2 - i3**2 / i4) / pi**2 / N_PLANCK


def record_per_photon_y() -> float:
    """D per photon / y^2 against the equal-energy blackbody (second order)."""
    def shape(x):
        n = planck(x)
        return x * n * (1 + n) * (x / np.tanh(0.5 * x) - 4.0)

    def weight(x):
        n = planck(x)
        return n * (1 + n)
    t = integral(shape, 3) / moment(4)  # energy matching shift t x n (1 + n)
    return 0.5 * integral(lambda x: (shape(x) - t * x * weight(x)) ** 2 / weight(x), 2) / pi**2 / N_PLANCK


def heat_count_per_photon(eps: float) -> float:
    """Q / T per photon for a relative energy release eps (first order)."""
    return eps * RHO_PLANCK / N_PLANCK


def readable_fraction_mu(eps: float) -> float:
    return record_per_photon_mu() * (mu_per_release() * eps) ** 2 / heat_count_per_photon(eps)


def readable_fraction_y(eps: float) -> float:
    return record_per_photon_y() * (0.25 * eps) ** 2 / heat_count_per_photon(eps)


def number_conserving_release(eps: float) -> tuple[float, float]:
    """(mu, scale) of the Bose-Einstein state with the photon number of the T = 1 blackbody and energy 1 + eps."""
    def scale_of(mu):
        return (N_PLANCK / number(lambda x: bose_einstein(x, mu))) ** (1.0 / 3.0)

    def gap(mu):
        return energy(lambda x: bose_einstein(x, mu)) * scale_of(mu) ** 4 / RHO_PLANCK - 1.0 - eps
    mu = brentq(gap, 1e-8, 3.0, xtol=1e-14, rtol=1e-13)
    return mu, scale_of(mu)


# 3. fading ------------------------------------------------------------------------------------------------------------
def visibility(z: float, z_th: float) -> float:
    return exp(-((z / z_th) ** 2.5))


def half_record_redshift(z_th: float) -> float:
    return z_th * (0.5 * log(2.0)) ** 0.4


def radiation_era_time(z: float, h0_km_s_mpc: float, omega_r: float) -> float:
    """Cosmic time in seconds deep in the radiation era."""
    return 1.0 / (2.0 * h0_km_s_mpc * 1e3 / MPC * np.sqrt(omega_r) * (1.0 + z) ** 2)


# 4. dilute late light -------------------------------------------------------------------------------------------------
def dilute_entropy_per_photon(w: float) -> float:
    n = lambda x: w * planck(x)  # noqa: E731
    return entropy(n) / number(n)


def dilute_readable_fraction(w: float, temperature_ratio: float) -> float:
    """1 - S / (E / T_0) for a diluted blackbody at T_s = temperature_ratio * T_0 (T_s >> T_0)."""
    return 1.0 - dilute_entropy_per_photon(w) / (temperature_ratio * RHO_PLANCK / N_PLANCK)
