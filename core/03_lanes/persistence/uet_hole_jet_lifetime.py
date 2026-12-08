"""Wave JL1 (topic 0.2): how long can the spin store alone pay for a jet that heats cluster gas?

Question (author 2026-12-07: "Black hole jets", then "คำนวณเลย" on this question; the question itself is an AI choice
from the field map topics/0.2_Black_Hole_Physics/Doc/LITERATURE_MAP_BH_JETS_2026-12-07.md). Wave BH2 gave the store
W = M - M_irr and a load that takes the fraction k = Omega_F / Omega_H of the rotational work. Here the load is the jet,
nothing falls in, and the question is how the delivered energy is spread in time.

Field (abstracts read 2026-12-07): Blandford-Znajek power ~ Phi^2 Omega_H^2 and MAD jet efficiency ~140% at a = 0.99
(Tchekhovskoy, Narayan, McKinney 2011, 1108.0412); MAD jets spin the hole down (Narayan et al. 2022, 2108.12380) towards
a = 0.5-0.6 when accretion also spins it up (Curd & Narayan 2022, 2209.12081); cavity powers balance cooling on average
(Rafferty et al. 2006, astro-ph/0605323, mean hole growth ~0.1 M_sun/yr). The field has answered the shape of spin-down
with accretion in simulations; the store-only limit is a textbook consequence of BZ + first law. This wave reproduces it
in BH2's words. Not UET-distinct.

G = c = 1, initial mass M0 = 1, slip torque Jdot = -g (Omega_H - Omega_F) with g held fixed (fixed magnetic flux on the
horizon, an AI assumption: with no inflow nothing is known to hold the flux, so g fixed is the most generous case for the
store when the field lines stay).

Results [AI derivation; checked in core/05_tests/physics/test_hole_jet_lifetime.py]
1. Path in J: dM/dJ = k Omega_H, dt/dJ = -1 / (g (1 - k) Omega_H). Power to the jet P = g k (1 - k) Omega_H^2, so in
   units of the starting power P0 every time below is a pure number times M0 c^2 / P0; g drops out.
2. Delivered energy at k = 1/2 from chi0 = 0.998 (thin-disc limit): E_jet = 0.0912 M0 c^2. Half of it arrives in
   0.090 M0 c^2/P0, about the naive E_jet/P0; 90% needs 0.343 M0 c^2/P0, 3.8 times longer, because the power falls as
   Omega_H^2. The power halves after 0.038 M0 c^2/P0 (chi0 = 0.998): Omega_H drops fast near maximal spin.
3. Late tail (small spin): J decays as exp(-t/tau_J), tau_J = 4 M^3 / (g (1 - k)), power as exp(-2 t/tau_J); the store
   never empties in finite time. Checked against the general path at chi0 = 1e-3.
4. Example sizes (AI round inputs, not data): M0 = 1e9 M_sun, M0 c^2 = 1.79e63 erg, chi0 = 0.998, k = 1/2.
   E_jet = 1.6e62 erg. At P0 = 1e45 erg/s the power halves in 2.2 Gyr, half the energy arrives in 5.1 Gyr, 90% in
   19 Gyr. At P0 = 3e46 erg/s the power halves in 0.07 Gyr and half the energy arrives in 0.17 Gyr.
   For comparison, accretion paying 1e45 erg/s at jet efficiency 1.4 needs 0.013 M_sun/yr.
5. So the store alone can carry a ~1e45 erg/s jet from a 1e9 M_sun hole for a few Gyr while its power falls; the most
   powerful outbursts drain it in ~0.2 Gyr and need inflow. Store time scales as M0 / P0.

Where it fails: fixed flux without inflow; k fixed; BZ to order Omega_H^2 only (higher-order terms in Omega_H, recall:
Tchekhovskoy et al. 2010, raise power near chi = 1); no accretion spin-up, no duty cycle, no heating channel (how jet
energy becomes heat is open in the field); M0 and P0 are AI round values. Mapping jet = BH2 load: AI, from the field.
"""

from __future__ import annotations

from math import log

from scipy.integrate import solve_ivp
from scipy.optimize import brentq

from uet_hole_engine import entropy, final_mass, omega_h, temperature

J_FLOOR = 1e-9  # end of the J path as a fraction of the starting J; the time diverges only logarithmically there

M_SUN_ERG = 1.989e33 * 2.998e10**2  # M_sun c^2 in erg
GYR_S = 3.156e16
YR_S = 3.156e7
M_SUN_G = 1.989e33
C2 = 2.998e10**2


def _omega(m: float, j: float) -> float:
    return omega_h(min(1.0, j / (m * m)), m)


def spin_path(chi0: float, k: float):
    """Dense solution in J (M0 = 1, g = 1) of y = (M, t, S_area); chi0 < 1 (T_H = 0 at chi = 1)."""
    if not 0.0 < chi0 < 1.0:
        raise ValueError("chi0 must lie in (0, 1)")
    def rhs(j, y):
        m = y[0]
        w = _omega(m, j)
        chi = min(1.0, j / (m * m))
        return [k * w, -1.0 / ((1.0 - k) * w), -(1.0 - k) * w / temperature(chi, m)]
    return solve_ivp(rhs, (chi0, chi0 * J_FLOOR), [1.0, 0.0, entropy(1.0, chi0)], method="DOP853",
                     rtol=1e-11, atol=1e-14, dense_output=True)


def jet_energy(chi0: float, k: float) -> float:
    """Total energy the jet receives as the spin empties, in M0 c^2 (BH2 result 3)."""
    return 1.0 - final_mass(chi0, k)


def start_power(chi0: float, k: float, g: float = 1.0) -> float:
    return g * k * (1.0 - k) * omega_h(chi0) ** 2


def time_to_fraction(chi0: float, k: float, f: float) -> float:
    """Time for the jet to receive the fraction f of jet_energy, in units of M0 c^2 / P0."""
    sol = spin_path(chi0, k)
    e = jet_energy(chi0, k)
    j = brentq(lambda x: (1.0 - sol.sol(x)[0]) - f * e, chi0 * J_FLOOR, chi0, xtol=1e-16, rtol=1e-14)
    return float(sol.sol(j)[1]) * start_power(chi0, k)


def power_half_time(chi0: float, k: float) -> float:
    """Time for the jet power to fall to P0 / 2, in units of M0 c^2 / P0."""
    sol = spin_path(chi0, k)
    w0 = omega_h(chi0)
    j = brentq(lambda x: _omega(sol.sol(x)[0], x) - w0 / 2**0.5, chi0 * J_FLOOR, chi0, xtol=1e-16, rtol=1e-14)
    return float(sol.sol(j)[1]) * start_power(chi0, k)


def time_domain(chi0: float, k: float, t_end: float) -> tuple[float, float]:
    """(M, J) at time t_end (g = 1) from dM/dt = -k (1 - k) Omega^2, dJ/dt = -(1 - k) Omega: a second route."""
    def rhs(t, y):
        w = _omega(y[0], y[1])
        return [-k * (1.0 - k) * w * w, -(1.0 - k) * w]
    sol = solve_ivp(rhs, (0.0, t_end), [1.0, chi0], method="DOP853", rtol=1e-12, atol=1e-15)
    return float(sol.y[0, -1]), float(sol.y[1, -1])


def small_spin_half_time(chi0: float, k: float) -> float:
    """Result 3: half the jet energy at small spin, tau_J ln2 / 2 in units of M0 c^2 / P0 (Omega_H ~ chi / 4)."""
    return 2.0 * log(2.0) * k * (chi0 / 4.0) ** 2


def example(m_sun: float, chi0: float, k: float, p_erg_s: float) -> dict:
    """Result 4 in physical units for an AI-chosen mass and starting power."""
    mc2 = m_sun * M_SUN_ERG
    unit_gyr = mc2 / p_erg_s / GYR_S
    return {
        "jet_energy_erg": jet_energy(chi0, k) * mc2,
        "half_energy_gyr": time_to_fraction(chi0, k, 0.5) * unit_gyr,
        "ninety_energy_gyr": time_to_fraction(chi0, k, 0.9) * unit_gyr,
        "power_half_gyr": power_half_time(chi0, k) * unit_gyr,
    }


def accretion_rate_msun_yr(p_erg_s: float, efficiency: float) -> float:
    return p_erg_s / (efficiency * C2) * YR_S / M_SUN_G


if __name__ == "__main__":
    for chi in (0.9, 0.998, 0.999999):
        print(chi, jet_energy(chi, 0.5), time_to_fraction(chi, 0.5, 0.5), time_to_fraction(chi, 0.5, 0.9),
              power_half_time(chi, 0.5))
    for p in (1e45, 3e46):
        print(p, example(1e9, 0.998, 0.5, p))
    print(accretion_rate_msun_yr(1e45, 1.4))
