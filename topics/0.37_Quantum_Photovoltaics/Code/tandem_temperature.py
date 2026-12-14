"""Does the legacy 45-48 % survive at a real roof temperature? (topic 0.37, 2026-12-14).

The earlier waves put the ceiling at 30.5 % (one layer), 42 % (two) and 48 % (three) with the cell at 300 K. But the
legacy engine (LEGACY_UNREVIEWED) describes a paint on a surface in the sun, and such a surface runs at 45-65 C, not
27 C. This wave asks what that costs.

Physics in words: the cell is also a warm body, so it glows. That glow is its dark current: the hotter the cell, the
more of it, and the more carriers recombine radiatively instead of leaving through the wires. The voltage a layer can
hold falls as kT ln(Jsc/J0), and J0 climbs steeply with temperature because it is a blackbody tail. The current
barely changes, since the gaps and the sunlight do not move. So the loss is almost entirely a voltage loss.
[AI reasoning, WRONG, kept for the record: "so a wide-gap layer loses a smaller fraction than a narrow-gap one".
The run below shows every stack losing the same fraction, about 0.13 % of its own output per K; what grows with the
number of layers is the absolute loss, because each layer contributes its own falling voltage to the same current.]

Method: the detailed-balance stack of tandem_three_and_concentration.py with the cell temperature as a parameter,
every other assumption unchanged (blackbody sun 5778 K, unconcentrated unless stated, one electron per absorbed
photon, radiative recombination only, each layer opaque above its gap, no re-absorption between layers, Boltzmann
dark current). Temperatures 300-340 K span a panel from a cool day to a hot roof [AI choice of range].
Nearest known theory: Shockley and Queisser 1961; the field's measured temperature coefficients for real modules
(about -0.3 to -0.45 % of output per K for silicon [recall]) are a sanity check, not a target, since real modules
also lose to non-radiative recombination.
Not UET-distinct. Note: Doc/NOTE_TANDEM_TEMPERATURE_2026-12-14.md.
"""
import functools
import math
import os
import sys

import numpy as np
from scipy.optimize import minimize_scalar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tandem_detailed_balance as td

Q = td.Q
K_B = td.K_B

@functools.lru_cache(maxsize=None)
def flux_sun(eg_milli):
    return td.photon_flux(eg_milli / 1000.0, td.T_SUN)

@functools.lru_cache(maxsize=None)
def flux_cell(eg_milli, t_milli):
    return td.photon_flux(eg_milli / 1000.0, t_milli / 1000.0)

def layers(gaps, t_cell, conc=1.0):
    out = []
    for i, eg in enumerate(gaps):
        key = int(round(eg * 1000))
        j = flux_sun(key) - (flux_sun(int(round(gaps[i - 1] * 1000))) if i else 0.0)
        out.append((Q * td.F_DIL * conc * j, Q * flux_cell(key, int(round(t_cell * 1000)))))
    return out

def v_of_j(j, jsc, j0, kt):
    if j >= jsc:
        return None
    v = kt * math.log((jsc - j) / j0)
    return v if v > 0 else None

def p_max(gaps, t_cell=300.0, conc=1.0, series=True):
    kt = K_B * t_cell
    cells = layers(gaps, t_cell, conc)
    if series:
        hi = min(c[0] for c in cells) * (1 - 1e-12)
        if hi <= 0:
            return 0.0
        def neg(j):
            vs = [v_of_j(j, c[0], c[1], kt) for c in cells]
            return 0.0 if any(v is None for v in vs) else -j * sum(vs)
        return -minimize_scalar(neg, bounds=(0.0, hi), method="bounded").fun
    total = 0.0
    for jsc, j0 in cells:
        if jsc <= 0:
            continue
        total += -minimize_scalar(lambda j: -(j * (v_of_j(j, jsc, j0, kt) or 0.0)),
                                  bounds=(0.0, jsc * (1 - 1e-12)), method="bounded").fun
    return total

def eff(gaps, t_cell=300.0, conc=1.0, series=True):
    return p_max(gaps, t_cell, conc, series) / (td.power_in() * conc)

STACKS = {"one layer (1.26)": [1.26],
          "two layers (1.64/0.94)": [1.64, 0.94],
          "three layers (1.86/1.22/0.74)": [1.86, 1.22, 0.74],
          "perovskite on silicon (1.68/1.12)": [1.68, 1.12]}

if __name__ == "__main__":
    # check 1: 300 K reproduces the earlier waves
    print(f"check at 300 K: one {eff([1.26])*100:.1f} % (30.5), two {eff([1.64, 0.94])*100:.1f} % (41.9), "
          f"three {eff([1.86, 1.22, 0.74])*100:.1f} % (47.8)")
    # check 2: as the cell approaches the sun's temperature no work is left (Carnot-like floor)
    print(f"check cell at the sun's temperature: {eff([1.26], td.T_SUN)*100:.3f} % (limit 0)")
    # check 3: the loss should be voltage only -- compare the current at the best point, 300 vs 340 K
    jsc3, j03 = layers([1.26], 300.0)[0]
    jsc34, j034 = layers([1.26], 340.0)[0]
    print(f"check Jsc unchanged with temperature: {jsc3:.4f} vs {jsc34:.4f} A/m^2; "
          f"dark current rises {j034/j03:.0f}x")

    print("\nefficiency against cell temperature (unconcentrated, series wiring):")
    print(f"   {'stack':34s} " + "".join(f"{t:>8.0f}K" for t in (300, 310, 320, 330, 340)) + "   d(eff)/dT (points/K)   % of output per K")
    for name, gaps in STACKS.items():
        es = [eff(gaps, t) for t in (300, 310, 320, 330, 340)]
        slope = (es[-1] - es[0]) / 40 * 100
        print(f"   {name:34s} " + "".join(f"{e*100:8.1f} " for e in es) +
              f"   {slope:+.4f}              {slope/ (es[0]*100) * 100:+.2f} %")

    print("\nat a hot roof (65 C = 338 K):")
    for name, gaps in STACKS.items():
        print(f"   {name:34s} {eff(gaps, 338.15)*100:5.1f} % (lost {(eff(gaps, 300) - eff(gaps, 338.15))*100:.1f} points)")
    x = 15.0
    print(f"\ntwo layers at {x:.0f} suns (the 45 % point of the previous wave), now at 338 K: "
          f"{eff([1.64, 0.94], 338.15, x)*100:.1f} % against {eff([1.64, 0.94], 300.0, x)*100:.1f} % at 300 K")
