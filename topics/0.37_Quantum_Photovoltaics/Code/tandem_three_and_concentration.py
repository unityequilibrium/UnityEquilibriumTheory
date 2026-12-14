"""Three layers, and how much concentration two layers need to reach 45-48 % (topic 0.37, 2026-12-14).

Follows tandem_detailed_balance.py (2026-12-14): two layers reach 41.9 % in series and 42.2 % separately wired,
against 30.5 % for one layer, so the engine's legacy 45-48 % (LEGACY_UNREVIEWED) is out of reach for two layers
under unconcentrated sunlight. Two ways remain: more layers, or concentrating the sunlight.

Physics in words:
  - More layers split the spectrum into more bands, so each band wastes less of the photon's excess energy. The gain
    shrinks with each added layer, because the next layer divides what is already a narrower waste.
  - Concentration works differently. A mirror or lens multiplies the photons arriving by X without changing the
    cell's own glow outward, so each layer's voltage rises by kT ln(X). It raises efficiency without adding layers.
    The ceiling is X = 46,200, the point where the cell sees the sun filling the whole sky [recall].

Method: same assumptions as the previous waves so every number compares directly (blackbody sun 5778 K, cell 300 K,
one electron per absorbed photon, radiative recombination only, each layer opaque above its gap, no re-absorption
between layers, Boltzmann dark current). Concentration multiplies the sun's dilution factor and the incident power
by X, leaving the dark current alone. Photon fluxes are cached on a 0.01 eV grid so the gap search is cheap.
Nearest known theory: Shockley and Queisser 1961; De Vos 1980 for stacks [recall]. Not UET-distinct.
Note: Doc/NOTE_TANDEM_THREE_AND_CONCENTRATION_2026-12-14.md.
"""
import functools
import math
import os
import sys

import numpy as np
from scipy.optimize import brentq, minimize_scalar

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tandem_detailed_balance as td

KT = td.KT
Q = td.Q
X_MAX = 46200.0        # full-sky concentration [recall]

@functools.lru_cache(maxsize=None)
def flux_sun(eg_milli):
    return td.photon_flux(eg_milli / 1000.0, td.T_SUN)

@functools.lru_cache(maxsize=None)
def flux_cell(eg_milli):
    return td.photon_flux(eg_milli / 1000.0, td.T_CELL)

def layers(gaps, conc=1.0):
    """(Jsc, J0) per layer for a stack of gaps given top-down (descending)."""
    out = []
    for i, eg in enumerate(gaps):
        key = int(round(eg * 1000))
        j = flux_sun(key) - (flux_sun(int(round(gaps[i - 1] * 1000))) if i else 0.0)
        out.append((Q * td.F_DIL * conc * j, Q * flux_cell(key)))
    return out

def v_of_j(j, jsc, j0):
    if j >= jsc:
        return None
    v = KT * math.log((jsc - j) / j0)
    return v if v > 0 else None

def p_max(gaps, conc=1.0, series=True):
    """Max power (W/m^2) of a stack; gaps top-down, descending."""
    cells = layers(gaps, conc)
    if series:
        hi = min(c[0] for c in cells) * (1 - 1e-12)
        if hi <= 0:
            return 0.0
        def neg(j):
            vs = [v_of_j(j, *c) for c in cells]
            return 0.0 if any(v is None for v in vs) else -j * sum(vs)
        return -minimize_scalar(neg, bounds=(0.0, hi), method="bounded").fun
    total = 0.0
    for jsc, j0 in cells:
        if jsc <= 0:
            continue
        total += -minimize_scalar(lambda j: -(j * (v_of_j(j, jsc, j0) or 0.0)),
                                  bounds=(0.0, jsc * (1 - 1e-12)), method="bounded").fun
    return total

def eff(gaps, conc=1.0, series=True):
    return p_max(gaps, conc, series) / (td.power_in() * conc)

def best_three(series, step=0.04):
    grid = np.round(np.arange(0.5, 2.61, step), 3)
    best = None
    for i1, e1 in enumerate(grid):
        if e1 < 1.2:
            continue
        for e2 in grid[(grid < e1 - step / 2) & (grid > 0.7)]:
            for e3 in grid[grid < e2 - step / 2]:
                e = eff([e1, e2, e3], series=series)
                if best is None or e > best[0]:
                    best = (e, e1, e2, e3)
    return best

def conc_for(target, gaps, series=True):
    """Concentration X at which a stack reaches `target` efficiency, or None within the full-sky ceiling."""
    f = lambda lx: eff(gaps, math.exp(lx), series) - target
    if f(math.log(X_MAX)) < 0:
        return None
    if f(0.0) > 0:
        return 1.0
    return math.exp(brentq(f, 0.0, math.log(X_MAX), xtol=1e-4))

if __name__ == "__main__":
    # check 1: X = 1 reproduces the previous wave's two-layer numbers
    print(f"check two layers at X=1: series {eff([1.64, 0.94])*100:.1f} % (previous 41.9), "
          f"separate {eff([1.80, 0.94], series=False)*100:.1f} % (previous 42.2)")
    # check 2: a three-stack with the bottom gap equal to the middle is the two-stack (the extra layer is dark)
    print(f"check degenerate third layer, separate wiring: {eff([1.80, 0.94, 0.9399999], series=False)*100:.2f} % "
          f"vs two layers {eff([1.80, 0.94], series=False)*100:.2f} %")
    # check 3: one junction at full-sky concentration against the field's ideal limit [recall ~40 %]
    one = max((eff([g], X_MAX), g) for g in np.round(np.arange(0.9, 1.6, 0.01), 2))
    print(f"check one junction at X={X_MAX:.0f}: {one[0]*100:.1f} % at {one[1]:.2f} eV (field quotes about 40 % [recall])")

    print("\nhow many layers, unconcentrated:")
    print(f"   one layer (earlier wave): 30.5 % at 1.26 eV")
    print(f"   two layers, series: 41.9 %; separate: 42.2 %")
    for series in (True, False):
        e, e1, e2, e3 = best_three(series)
        print(f"   three layers, {'series':8s}" if series else f"   three layers, {'separate':8s}", end="")
        print(f": {e*100:.1f} % at {e1:.2f} / {e2:.2f} / {e3:.2f} eV")

    print("\nconcentration needed for two layers (top 1.64 / bottom 0.94 eV, series):")
    for target in (0.45, 0.48):
        x = conc_for(target, [1.64, 0.94])
        print(f"   {target*100:.0f} %: X = {x:.0f} suns" if x else f"   {target*100:.0f} %: not reachable below full sky")
    print("efficiency of that pair against concentration:")
    for x in (1, 10, 100, 1000, X_MAX):
        print(f"   X = {x:6.0f}: {eff([1.64, 0.94], x)*100:.1f} %")
