"""Wave MT1 (topics 0.12 and 0.22): the trace in matter. Do the ash and the light of one burn form one ledger?

Question (author 2026-11-30 "continue with the trace in matter"; AUTHOR_PROPOSITION items 4, 7, 9): VT1 put the trace
of energy use in radiation and matter. Nuclear ash is the trace left in matter. Does the ledger that gives the light
also give the ash and the lifetime, so that one record can be computed from the other?

The field has answered the cosmic balance: Fukugita and Peebles 2004 (astro-ph/0406095, sections 2.6 to 2.8 read)
find 5.3 +- 1.1 e-6 (ash, without neutrinos) against 4.8 +- 1.4 e-6 (light, corrected for redshift) in units of the
critical density, with a redshift factor 2.0 +- 0.15. A Test Card would repeat that (STANDARD 16 B1), so none is
drafted: this wave derives the ledger and shows that it reproduces their factors (the redshift factor of the
Madau and Dickinson history is 1.83, 2.00 and 2.09 for cutoffs z = 2, 3 and 5; the first is just below their range). Star formation history: Madau and
Dickinson 2014 (1403.0007, fit read through a page query). Steady-state ages: Little's law and renewal theory.

Units: energies per comoving volume in units of the ash energy; k_B = 1.

Results [AI derivation; checked in core/05_tests/physics/test_ash_and_light.py]
1. One burn, records with different fading. With comoving emissivity e(t), the record with fading exponent p is
   R_p = int e(t) (1 + z)^-p dt: ash energy and photon (nat) number have p = 0, the energy of light, neutrinos or
   gravitational waves has p = 1. Both follow from the conserving exchange of VT1 (J = 0).
2. So the ratio light / ash = (1 - f_nu) <1/(1 + z)> dates the burn without a star model: the mean of 1 + z over the
   burn is at least ash / light (Jensen), and R_p is log-convex in p, so further records can only be consistent or
   not (R_1^2 <= R_0 R_2).
3. Fuel, not bits, is conserved between the records. In nats against a bath at T_0 the spent fuel E / T_0 splits into
   entropy made at emission, s E / (e T_s) (4/3 E / T_s for undiluted blackbody light), and free energy still in the
   light. The burn of a star moves nearly all its free energy into light; most of the entropy is made later, where the
   light is absorbed.
4. Layer 3: ash is the spent store, A = F_0 - F. In a steady population (N = b tau) with burn P = P_0 (F / F_0)^n from
   F_0 to x F_0, the mean ash fraction per member is
       <A> / F_0 = 1 - [ (1 - n)(1 - x^(2-n)) ] / [ (2 - n)(1 - x^(1-n)) ]   (limits by continuity at n = 1, 2),
   which is (1 - x) / 2 for constant burn: the "half the helium" that Fukugita and Peebles assume for main sequence
   stars is the n = 0, x = 0 case. So light, ash and abundance of one population share F_0 and tau.

What this does not give: the efficiency q (nuclear masses are measured), star formation history, the missing-energy
question (Lambda keeps nothing), chemical or biological ash, how much of the ash is readable. In a closed burn only
the sum of records is fixed; their use as a dating tool assumes instantaneous emission and no reburning.
Not UET-distinct.
"""

from __future__ import annotations

from math import log, pi

import numpy as np
from scipy.integrate import quad, solve_ivp
from scipy.special import zeta


# 1. nuclear energy ----------------------------------------------------------------------------------------------------
def release_fraction(fuel_mass: float, ash_mass: float) -> float:
    """Energy released per unit fuel rest mass (atomic masses, same baryon number)."""
    return 1.0 - ash_mass / fuel_mass


# 2. records of one burn -----------------------------------------------------------------------------------------------
def hubble(z, omega_m: float, omega_l: float):
    return np.sqrt(omega_m * (1.0 + z) ** 3 + (1.0 - omega_m - omega_l) * (1.0 + z) ** 2 + omega_l)


def record(emissivity, p: float, z_max: float, omega_m: float, omega_l: float) -> float:
    """R_p = int e(z) (1 + z)^-p dt in units of 1 / H_0."""
    def f(z):
        return emissivity(z) * (1.0 + z) ** (-p - 1.0) / hubble(z, omega_m, omega_l)
    return quad(f, 0.0, z_max, epsabs=0.0, epsrel=1e-11, limit=400)[0]


def mean_fade(emissivity, z_max: float, omega_m: float, omega_l: float) -> float:
    """<1 / (1 + z)> over the burn."""
    return record(emissivity, 1.0, z_max, omega_m, omega_l) / record(emissivity, 0.0, z_max, omega_m, omega_l)


def mean_one_plus_z(emissivity, z_max: float, omega_m: float, omega_l: float) -> float:
    return record(emissivity, -1.0, z_max, omega_m, omega_l) / record(emissivity, 0.0, z_max, omega_m, omega_l)


def light_from_ash(ash_energy: float, neutrino_fraction: float, fade: float) -> float:
    return ash_energy * (1.0 - neutrino_fraction) * fade


def dating_bound(ash_energy: float, neutrino_fraction: float, light_energy: float) -> float:
    """Lower bound on the burn-weighted mean of 1 + z."""
    return ash_energy * (1.0 - neutrino_fraction) / light_energy


def madau_dickinson(z):
    """Star formation rate density, solar masses per year per cubic megaparsec (Madau and Dickinson 2014 fit)."""
    return 0.015 * (1.0 + z) ** 2.7 / (1.0 + ((1.0 + z) / 2.9) ** 5.6)


def evolve_fluids(emissivity, neutrino_fraction: float, matter0: float, z_start: float, omega_m: float, omega_l: float):
    """Proper energy densities (matter including ash, light, neutrinos, comoving ash energy) today from the continuity
    equations with a conserving exchange. `emissivity(z)` is per comoving volume per unit 1 / H_0."""
    def rhs(u, y):  # u = ln a
        a = np.exp(u)
        z = 1.0 / a - 1.0
        h = hubble(z, omega_m, omega_l)
        q = emissivity(z) / a**3 / h  # proper energy rate per e-fold
        matter, light, nu, _ = y
        return [-3 * matter - q, -4 * light + (1 - neutrino_fraction) * q, -4 * nu + neutrino_fraction * q,
                emissivity(z) / h]
    a0 = 1.0 / (1.0 + z_start)
    sol = solve_ivp(rhs, (np.log(a0), 0.0), [matter0 / a0**3, 0.0, 0.0, 0.0], method="DOP853", rtol=1e-11, atol=1e-13)
    return sol.y[:, -1]


# 3. nats --------------------------------------------------------------------------------------------------------------
def emission_entropy_per_energy(source_temperature: float) -> float:
    """Entropy of undiluted blackbody light per unit energy, 4 / (3 T_s)."""
    return 4.0 / (3.0 * source_temperature)


def fuel_split(energy: float, bath_temperature: float, entropy_per_energy: float) -> tuple[float, float, float]:
    """(spent fuel in nats, entropy made at emission, free energy still in the light / T_0)."""
    spent = energy / bath_temperature
    made = energy * entropy_per_energy
    return spent, made, spent - made


def light_relative_entropy(source_temperature: float, bath_temperature: float) -> float:
    """D of blackbody light at T_s against the bath field at T_0, per unit volume."""
    def f(x):  # x = omega / T_s
        ratio = source_temperature / bath_temperature
        n, log_b = 1.0 / np.expm1(x), -(x * ratio + np.log(-np.expm1(-x * ratio)))
        log1p_b = -np.log(-np.expm1(-x * ratio))
        return x**2 * (n * (np.log(n) - log_b) - (1 + n) * (np.log1p(n) - log1p_b))
    total = sum(quad(f, a, b, epsabs=0.0, epsrel=1e-11, limit=400)[0] for a, b in ((1e-9, 1.0), (1.0, 60.0)))
    return total * source_temperature**3 / pi**2


# 4. layer 3 -----------------------------------------------------------------------------------------------------------
def lifetime(n: float, x: float) -> float:
    """tau P_0 / F_0 for P = P_0 (F / F_0)^n from F_0 to x F_0."""
    if abs(n - 1.0) < 1e-9:
        return -log(x)
    return (1.0 - x ** (1.0 - n)) / (1.0 - n)


def mean_store(n: float, x: float) -> float:
    """Mean F / F_0 over ages uniform in [0, tau]: int f df / P over int df / P."""
    top = -log(x) if abs(n - 2.0) < 1e-9 else (1.0 - x ** (2.0 - n)) / (2.0 - n)
    return top / lifetime(n, x)


def mean_ash_fraction(n: float, x: float) -> float:
    return 1.0 - mean_store(n, x)


def age_to_store(n: float, t: float) -> float:
    """F / F_0 at age t (units F_0 / P_0)."""
    if abs(n - 1.0) < 1e-9:
        return float(np.exp(-t))
    return float((1.0 - (1.0 - n) * t) ** (1.0 / (1.0 - n)))


def blackbody_energy(temperature: float) -> float:
    return pi**2 / 15.0 * temperature**4


def blackbody_photons(temperature: float) -> float:
    return 2.0 * zeta(3) / pi**2 * temperature**3
