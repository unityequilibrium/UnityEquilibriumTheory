"""Detailed-balance limit of a two-layer tandem under a blackbody sun (topic 0.37, 2026-12-14).

Follows detailed_balance_limit.py (2026-12-13), which found 30.5 % for one junction at 1.26 eV and 29.0 % for a
1.55 eV perovskite, against the engine's legacy 45-48 % (LEGACY_UNREVIEWED). This wave asks what two layers give.

Physics in words: one layer wastes light twice. Photons below its gap pass through; photons far above it lose the
excess as heat at once. A wide-gap layer over a narrow-gap one cuts both losses: the top takes the blue light at
high voltage, the bottom takes the red light the top passes. Wiring matters. In series (two terminals) the same
current must cross both layers, so the weaker throttles the stronger; with separate wiring (four terminals) neither
throttles the other, so four terminals can never do worse.

Method (same assumptions as the one-junction wave, so the two can be compared):
  - sun: blackbody 5778 K diluted by (R_sun / 1 au)^2, unconcentrated; cell at 300 K; one electron per absorbed
    photon; radiative recombination only.
  - top layer absorbs every photon above Eg1; the bottom absorbs those between Eg2 and Eg1 [AI simplification: the
    top is opaque above its gap, the layers do not re-absorb each other's emission, and each emits from one face].
  - Boltzmann form of the dark current: emission(mu) = J0 exp(mu / kT), since (E - mu) >> kT here. This makes
    J = Jsc - J0 exp(V/kT), so V(J) is analytic and the two-terminal current match can be solved directly.
    Checked below against the full Bose-Einstein integral of the earlier script.
  - series (2-terminal): one current J through both, maximise J (V1(J) + V2(J)); separate (4-terminal): maximise
    each layer's own J V.
Nearest known theory: Shockley and Queisser 1961 for one junction; De Vos 1980 for tandems [recall]. Not UET-distinct:
no UET equation enters. Note: Doc/NOTE_TANDEM_DETAILED_BALANCE_2026-12-14.md.
"""
import math

import numpy as np
from scipy.integrate import quad
from scipy.optimize import minimize_scalar

K_B = 8.617333262e-5
Q = 1.602176634e-19
H = 6.62607015e-34
C = 2.99792458e8
T_SUN, T_CELL = 5778.0, 300.0
F_DIL = (6.957e8 / 1.495978707e11) ** 2
KT = K_B * T_CELL

def photon_flux(eg, t, mu=0.0):
    """Blackbody photon flux above eg (photons m^-2 s^-1), chemical potential mu (eV)."""
    pref = 2 * np.pi / (H ** 3 * C ** 2) * Q ** 3
    f = lambda e: e * e / np.expm1((e - mu) / (K_B * t))
    return pref * quad(f, eg, eg + 60 * K_B * t + 10)[0]

def power_in():
    return F_DIL * 5.670374419e-8 * T_SUN ** 4

def cell(eg_lo, eg_hi=None):
    """Short-circuit current and dark current of a layer absorbing between eg_lo and eg_hi (eV)."""
    jsc = Q * F_DIL * photon_flux(eg_lo, T_SUN)
    if eg_hi is not None:
        jsc -= Q * F_DIL * photon_flux(eg_hi, T_SUN)
    return jsc, Q * photon_flux(eg_lo, T_CELL)

def v_of_j(j, jsc, j0):
    """Voltage at current j from J = Jsc - J0 exp(V/kT); None if j is not reachable."""
    if j >= jsc:
        return None
    v = KT * math.log((jsc - j) / j0)
    return v if v > 0 else None

def p_max_single(jsc, j0):
    res = minimize_scalar(lambda j: -(j * (v_of_j(j, jsc, j0) or 0.0)), bounds=(0.0, jsc * (1 - 1e-12)),
                          method="bounded")
    return -res.fun

def tandem(eg1, eg2, series=True):
    """Max power (W/m^2) of a two-layer stack, eg1 on top (eg1 > eg2)."""
    jsc1, j01 = cell(eg1)
    jsc2, j02 = cell(eg2, eg1)
    if series:
        hi = min(jsc1, jsc2) * (1 - 1e-12)
        def neg_p(j):
            v1, v2 = v_of_j(j, jsc1, j01), v_of_j(j, jsc2, j02)
            return 0.0 if v1 is None or v2 is None else -j * (v1 + v2)
        return -minimize_scalar(neg_p, bounds=(0.0, hi), method="bounded").fun
    return p_max_single(jsc1, j01) + p_max_single(jsc2, j02)

if __name__ == "__main__":
    # check 1: the Boltzmann dark-current form against the full integral of the one-junction wave
    for eg in (1.26, 1.55):
        jsc, j0 = cell(eg)
        approx = p_max_single(jsc, j0) / power_in()
        def neg_full(v):
            return -(jsc - Q * photon_flux(eg, T_CELL, mu=v)) * v
        full = -minimize_scalar(neg_full, bounds=(0.0, eg - 1e-3), method="bounded").fun / power_in()
        print(f"check one junction at {eg:.2f} eV: Boltzmann {approx*100:.2f} % vs full integral {full*100:.2f} %")
    # check 2: with both gaps equal the bottom layer gets no light, so separately wired the stack is one junction,
    # while in series the dark bottom layer passes no current and the stack gives nothing (the throttling limit).
    jsc, j0 = cell(1.26)
    print(f"check equal gaps, separate wiring: {tandem(1.2600001, 1.26, series=False)/power_in()*100:.2f} % vs single "
          f"{p_max_single(jsc, j0)/power_in()*100:.2f} %; in series: "
          f"{tandem(1.2600001, 1.26, series=True)/power_in()*100:.2f} % (dark layer blocks the current)")
    print(f"incident power {power_in():.0f} W/m^2")

    best = {True: None, False: None}
    for eg1 in np.arange(1.2, 2.31, 0.02):
        for eg2 in np.arange(0.5, eg1 - 0.05, 0.02):
            for series in (True, False):
                e = tandem(eg1, eg2, series) / power_in()
                if best[series] is None or e > best[series][0]:
                    best[series] = (e, eg1, eg2)
    for series in (True, False):
        e, eg1, eg2 = best[series]
        print(f"best {'series (2-terminal)' if series else 'separate (4-terminal)'}: top {eg1:.2f} eV, "
              f"bottom {eg2:.2f} eV, efficiency {e*100:.1f} %")

    print("\nperovskite-on-silicon, the field's own tandem (top 1.68 eV [recall], bottom 1.12 eV):")
    for series in (True, False):
        print(f"   {'series' if series else 'separate'}: {tandem(1.68, 1.12, series)/power_in()*100:.1f} %")
    print("one layer at 1.55 eV (previous wave): 29.0 %")
