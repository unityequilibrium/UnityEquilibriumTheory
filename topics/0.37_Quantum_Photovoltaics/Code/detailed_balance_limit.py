"""Shockley-Queisser detailed-balance limit for one junction under a blackbody sun (topic 0.37, 2026-12-13).

Sun: blackbody at 5778 K diluted by f = (R_sun / 1 au)^2, unconcentrated; cell: blackbody at 300 K emitting
above its gap, every photon above the gap gives one electron, radiative recombination only. A blackbody sun
stands in for the AM1.5G spectrum (not downloaded), so the numbers differ from the AM1.5G figures by about a
percentage point. Not UET-distinct: Shockley and Queisser (1961). Note: Doc/NOTE_DETAILED_BALANCE_2026-12-13.md.
"""
import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar

K_B = 8.617333262e-5          # eV/K
Q = 1.602176634e-19           # C
H = 6.62607015e-34; C = 2.99792458e8
T_SUN, T_CELL = 5778.0, 300.0
F_DIL = (6.957e8 / 1.495978707e11) ** 2

def photon_flux(eg, t, mu=0.0):
    """Blackbody photon flux above eg (photons m^-2 s^-1, hemispherical) with chemical potential mu (eV)."""
    pref = 2 * np.pi / (H ** 3 * C ** 2) * Q ** 3          # E in eV -> SI
    f = lambda e: e * e / np.expm1((e - mu) / (K_B * t))
    return pref * quad(f, eg, eg + 60 * K_B * t + 10)[0]

def power_in():
    sigma = 5.670374419e-8
    return F_DIL * sigma * T_SUN ** 4

def efficiency(eg):
    j_sun = Q * F_DIL * photon_flux(eg, T_SUN)
    def neg_p(v):
        j = j_sun - Q * photon_flux(eg, T_CELL, mu=v)
        return -j * v
    res = minimize_scalar(neg_p, bounds=(0.0, eg - 1e-3), method="bounded")
    return -res.fun / power_in()

if __name__ == "__main__":
    print(f"incident power {power_in():.0f} W/m^2")
    gaps = np.arange(0.6, 2.41, 0.02)
    eff = [efficiency(g) for g in gaps]
    i = int(np.argmax(eff))
    print(f"best gap {gaps[i]:.2f} eV, efficiency {eff[i]*100:.1f} %")
    for g in (1.12, 1.34, 1.55, 1.73):
        print(f"gap {g:.2f} eV: {efficiency(g)*100:.1f} %")
