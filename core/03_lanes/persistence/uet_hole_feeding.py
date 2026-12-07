"""Wave JF1 (topic 0.2): can hot (Bondi) gas pay for the measured jets, or must the hole draw on spin or cold gas?

Question (author 2026-12-07: "Hot vs cold feeding", then "คำนวณเลย"; the question and the thresholds are AI choices
from topics/0.2_Black_Hole_Physics/Doc/LITERATURE_MAP_BH_JETS_2026-12-07.md). BH2 gave the hole's spin store, JL1 how
long it can pay a jet, EH1 and T045 where the jet's energy goes. This wave is the income side: how much rest-mass
power hot gas brings in, compared with the cavity power that goes out.

Field: Bondi 1952 rate; Allen et al. 2006 (astro-ph/0602549 [abstract]): P_jet tracks P_Bondi, ~2.2% of the Bondi
rest-mass power goes into jets in 9 galaxies; Rafferty et al. 2006 (astro-ph/0605323) eqs. 6-7 and Table 3 give
Bondi ratios for 33 systems (accretion for P_cav at efficiency 0.1 over the Bondi rate); MAD jets reach ~140% of the
accreted rest mass at a = 0.99 (Tchekhovskoy, Narayan, McKinney 2011, 1108.0412 [abstract]). The field has answered
this per system; the wave reproduces it and adds the spin-store time from JL1. Not UET-distinct.

Results [AI derivation; checked in core/05_tests/physics/test_hole_feeding.py]
1. Bondi rate for gamma = 5/3 (lambda = 1/4), c_s^2 = gamma kT / (mu m_p), mu = 0.62, rho = 1.17 n_e m_p:
       Mdot_B = 4 pi lambda (G M)^2 rho / c_s^3,   R_B = 2 G M / c_s^2.
   In the paper's units this is 0.0132 (n_e/cm^-3) (kT/keV)^-3/2 (M/1e9 M_sun)^2 M_sun/yr and
   R_B = 0.0334 (kT/keV)^-1 (M/1e9 M_sun) kpc, against Rafferty eqs. 6-7: 0.012 and 0.031 (mu and rho conventions).
2. Jet efficiency against hot gas: eta = P_cav / (Mdot_B c^2) = 0.1 x (Rafferty's Bondi ratio). Classes (AI choice):
   eta <= 1 hot gas pays without spin; 1 < eta <= 1.4 needs the MAD spin draw; eta > 1.4 hot gas at the measured
   central density cannot pay, so cold gas, denser gas near the hole, or the spin store must.
3. For eta > 1.4, the time the spin store alone can carry the measured power: half the jet share in
   0.090 M c^2 / P_cav (JL1, chi0 = 0.998, k = 1/2).
Numbers on the Rafferty sample: topics/0.2_Black_Hole_Physics/Result/jf1_feeding_2026-12-07.json (script
core/03_lanes/persistence/jf1_feeding_rafferty.py).

Where it fails: the central density is measured at ~0.1-1 kpc, far outside R_B (tens of pc), so Mdot_B is a lower
or upper bound depending on the unseen profile; spherical, non-rotating, adiabatic inflow; P_cav uses buoyancy ages
(the paper calls it a lower limit); the 1.4 ceiling is one simulation family. Thresholds and the mapping
(income = Bondi rest-mass power, store = BH2) are AI choices.
"""

from __future__ import annotations

from math import pi, sqrt

G = 6.674e-8
M_P = 1.6726e-24
KEV = 1.602177e-9
M_SUN = 1.989e33
C = 2.998e10
YR = 3.156e7
KPC = 3.0857e21
GAMMA = 5.0 / 3.0
LAMBDA = 0.25
MU = 0.62
MU_E = 1.17
JL1_HALF = 0.090  # JL1: half the jet share of the store, in M c^2 / P0 (chi0 = 0.998, k = 1/2)
MAD_CEILING = 1.4


def sound_speed2(kT_keV: float) -> float:
    return GAMMA * kT_keV * KEV / (MU * M_P)


def bondi_rate(n_e: float, kT_keV: float, m_sun: float) -> float:
    """Mdot_B in g/s for electron density n_e (cm^-3), temperature kT (keV), hole mass in M_sun."""
    gm = G * m_sun * M_SUN
    return 4.0 * pi * LAMBDA * gm**2 * MU_E * M_P * n_e / sound_speed2(kT_keV) ** 1.5


def bondi_radius_kpc(kT_keV: float, m_sun: float) -> float:
    return 2.0 * G * m_sun * M_SUN / sound_speed2(kT_keV) / KPC


def rate_coefficient() -> float:
    """Result 1: Mdot_B in M_sun/yr at n_e = 1, kT = 1 keV, M = 1e9 M_sun."""
    return bondi_rate(1.0, 1.0, 1e9) * YR / M_SUN


def radius_coefficient() -> float:
    return bondi_radius_kpc(1.0, 1e9)


def efficiency(p_cav_erg_s: float, n_e: float, kT_keV: float, m_sun: float) -> float:
    return p_cav_erg_s / (bondi_rate(n_e, kT_keV, m_sun) * C * C)


def feeding_class(eta: float) -> str:
    if eta <= 1.0:
        return "hot gas pays"
    if eta <= MAD_CEILING:
        return "needs spin draw"
    return "hot gas cannot pay"


def spin_half_time_gyr(m_sun: float, p_cav_erg_s: float) -> float:
    return JL1_HALF * m_sun * M_SUN * C * C / p_cav_erg_s / (1e9 * YR)
