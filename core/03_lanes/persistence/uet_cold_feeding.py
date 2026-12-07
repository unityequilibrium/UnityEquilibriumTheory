"""Wave CF1 (topic 0.2): how much of the gas that cools must the hole swallow to pay for its jet?

Question (author 2026-12-07: "Cold-feeding rate", then "คำนวณเลย"; the question is an AI choice from
topics/0.2_Black_Hole_Physics/Doc/LITERATURE_MAP_BH_JETS_2026-12-07.md, row "where the hole gets its fuel"). JF1 found
that hot (Bondi) gas cannot pay 21 of 28 jets; PT1 asked when hot gas turns into rain. This wave sizes the rain: the
cooling-flow rate, the part the hole must take, and how that compares with the cooling measured in X-ray spectra.

Field: classical cooling flow, gas radiating its enthalpy (Fabian 1994 [recall]); X-ray spectra show net cooling to low
temperature well below the classical rate (Peterson & Fabian 2006 [recall]; Rafferty et al. 2006, astro-ph/0605323,
Table 2 "net cooling rate to low temperatures"); simulations of precipitation need only 1e-3 (Sharma et al. 2012,
1106.4816 [abstract]) to 5e-5 (Prasad, Sharma, Babul 2015, 1504.02215 [abstract]) of the inflow turned into jet energy;
chaotic cold accretion delivers clouds by collisions (Gaspari, Ruszkowski, Oh 2013 [recall]). The field has these
numbers; the wave reproduces the budget in BH2's income words and applies it per system. Not UET-distinct.
Mapping (income = cold gas reaching the hole, rest-mass to jet at efficiency eta): AI, from the field.

Results [AI derivation; checked in core/05_tests/physics/test_cold_feeding.py]
1. Gas that cools isobarically from T gives up its enthalpy c_p T = (5/2) kT / (mu m_p) per unit mass (gamma = 5/3),
   so the classical rate is Mdot_cool = 2 mu m_p L_cool / (5 kT).
2. A jet of power P at efficiency eta needs Mdot_hole = P / (eta c^2). The fraction of the cooling gas the hole must
   take is f = Mdot_hole / Mdot_cool = (5 kT / (2 mu m_p c^2 eta)) (P / L_cool): it does not depend on the size of
   the system, only on temperature, efficiency and the heating balance P / L_cool. At kT = 3 keV, eta = 0.1,
   P = L_cool: f = 1.3e-4. For L_cool = 1e44 erg/s: Mdot_cool = 135 M_sun/yr, Mdot_hole = 0.018 M_sun/yr.
3. A cold store of mass M_cold pays the jet for t = eta M_cold c^2 / P (1e10 M_sun, eta = 0.1, 1e44 erg/s: 570 Gyr).
4. Rafferty sample (20 systems with P_cav, L_cool, central kT and the Table 2 cooling rate): at eta = 0.1 the hole
   must take a median 1.3e-3 of the classical rate (2.7e-3 at twice the central kT), range 5.7e-5 to 0.079; against
   the Table 2 rate a median 2.6e-3, range 1.5e-4 to 0.061 (highest MS 0735.6+7421), none above 0.1; for the 16 that
   JF1 found hot gas cannot pay, median 3.7e-3. The Table 2 rate is a median 0.66 of the classical one here.
   Numbers: topics/0.2_Black_Hole_Physics/Result/cf1_cold_feeding_2026-12-07.json (script
   core/03_lanes/persistence/cf1_cold_feeding_rafferty.py).

Where it fails: one temperature for the cooling gas (the central kT and twice it bracket it, AI choice); L_cool is
the luminosity inside r_cool, P_cav uses buoyancy ages (lower limit); eta = 0.1 and the MAD 1.4 are field values, not
measured per system; how clouds lose angular momentum on the way in is not modelled.
"""

from __future__ import annotations

K_B_KEV = 1.602177e-9  # erg per keV
M_P = 1.6726e-24
MU = 0.62
C = 2.998e10
M_SUN = 1.989e33
YR = 3.156e7
GAMMA = 5.0 / 3.0


def enthalpy_per_mass(kT_keV: float, gamma: float = GAMMA) -> float:
    """c_p T for an ideal gas, erg/g."""
    return gamma / (gamma - 1.0) * kT_keV * K_B_KEV / (MU * M_P)


def cooling_rate(l_cool: float, kT_keV: float) -> float:
    """Result 1: classical cooling-flow rate, g/s."""
    return l_cool / enthalpy_per_mass(kT_keV)


def hole_rate(p_jet: float, eta: float) -> float:
    return p_jet / (eta * C * C)


def fraction_needed(p_jet: float, l_cool: float, kT_keV: float, eta: float) -> float:
    """Result 2: f = Mdot_hole / Mdot_cool."""
    return 2.5 * kT_keV * K_B_KEV / (MU * M_P * C * C * eta) * p_jet / l_cool


def msun_per_yr(rate_g_s: float) -> float:
    return rate_g_s * YR / M_SUN


def store_time_gyr(m_cold_msun: float, p_jet: float, eta: float) -> float:
    """Result 3."""
    return eta * m_cold_msun * M_SUN * C * C / p_jet / (1e9 * YR)


if __name__ == "__main__":
    print(fraction_needed(1e44, 1e44, 3.0, 0.1), msun_per_yr(cooling_rate(1e44, 3.0)),
          msun_per_yr(hole_rate(1e44, 0.1)), store_time_gyr(1e10, 1e44, 0.1))
