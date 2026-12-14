"""How many degrees can passive cooling take off a solar cell, and what is that worth? (topic 0.37, 2026-12-14).

tandem_temperature.py found every stack loses about 0.13 % of its own output per kelvin, and that a 65 C roof pulls a
three-layer stack from 47.8 % down to 45.3 %. So the next question is how cool a panel can be kept with no moving
parts, and how many points that buys back.

Physics in words: a panel absorbs most of the sunlight that lands on it and turns only part into electricity. The
rest becomes heat, which leaves two ways: radiated to the sky (mostly through the 8-13 um window, where a clear sky
looks much colder than the air) and carried off by the air. The panel settles where
    absorbed - electricity out = radiated + convected,
which is one equation for the cell temperature, except that the efficiency in it depends on that same temperature, so
the two must be solved together. The usual hope is a "radiative cooling" coating with high emissivity; but ordinary
panel glass already emits at about 0.85 in the infrared, so such a coating can only add the last slice.
[AI expectation before the numbers: convection, not emissivity, sets the temperature, so passive coatings buy only a
few kelvin and well under a point of efficiency.]

Method: steady-state balance with
  - absorbed = alpha G, alpha 0.9 [recall, typical module];
  - radiated = eps sigma (T^4 - T_sky^4), sky temperature T_air - 20 K for a clear sky [recall];
  - convected = h (T - T_air), h 5 W/m^2K in still air, 15 in a light breeze, 30 in wind [recall];
  - electricity = eff(T) G, with eff from tandem_temperature.py (same detailed-balance stack, blackbody sun), so the
    thermal and the photovoltaic parts of the wave use one model.
Independent check: the field's NOCT condition (800 W/m^2, 20 C air, 1 m/s wind) puts a typical module near 45 C,
that is about 25 K above the air [recall]. Not UET-distinct; no UET equation enters.
Note: Doc/NOTE_PASSIVE_COOLING_BALANCE_2026-12-14.md.
"""
import os
import sys

from scipy.optimize import brentq

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import tandem_temperature as tt

SIGMA = 5.670374419e-8
ALPHA = 0.9
SKY_DROP = 20.0

def cell_temperature(gaps, g=1000.0, t_air=298.15, eps=0.85, h=15.0, sky_drop=SKY_DROP, electric=True):
    """Steady cell temperature (K) from the energy balance."""
    t_sky = t_air - sky_drop
    def imbalance(t):
        out = tt.eff(gaps, t) * g if electric else 0.0
        return ALPHA * g - out - eps * SIGMA * (t ** 4 - t_sky ** 4) - h * (t - t_air)
    return brentq(imbalance, t_air - 50.0, t_air + 200.0, xtol=1e-4)

STACKS = {"one layer (1.26)": [1.26],
          "two layers (1.64/0.94)": [1.64, 0.94],
          "three layers (1.86/1.22/0.74)": [1.86, 1.22, 0.74]}

if __name__ == "__main__":
    # check 1: Stefan-Boltzmann arithmetic at the hot-roof temperature of the previous wave
    print(f"check radiated power at 338 K, eps 0.9: {0.9 * SIGMA * 338.0 ** 4:.0f} W/m^2")
    # check 2: the field's NOCT condition, 800 W/m^2, 20 C air, light wind -> about 45 C [recall]
    t_noct = cell_temperature([1.26], g=800.0, t_air=293.15, h=12.0)
    print(f"check NOCT (800 W/m^2, 20 C air): cell {t_noct - 273.15:.1f} C, "
          f"{t_noct - 293.15:.1f} K above air (field quotes about 45 C, 25 K [recall])")
    # check 3: switching the electricity off must make the panel hotter, by about eff*G / (dloss/dT)
    t_on = cell_temperature([1.86, 1.22, 0.74])
    t_off = cell_temperature([1.86, 1.22, 0.74], electric=False)
    print(f"check electricity carries heat away: three layers {t_on - 273.15:.1f} C with power taken out, "
          f"{t_off - 273.15:.1f} C with none ({t_off - t_on:.1f} K hotter)")

    print("\ncell temperature and efficiency at 1000 W/m^2, 25 C air:")
    print(f"   {'stack':32s} {'wind':>12s} {'eps':>6s} {'T cell':>9s} {'above air':>11s} {'efficiency':>11s}")
    for name, gaps in STACKS.items():
        for label, h in (("still air", 5.0), ("light breeze", 15.0), ("windy", 30.0)):
            for eps in (0.85, 0.97):
                t = cell_temperature(gaps, h=h, eps=eps)
                print(f"   {name:32s} {label:>12s} {eps:6.2f} {t - 273.15:8.1f}C {t - 298.15:10.1f}K "
                      f"{tt.eff(gaps, t) * 100:10.1f} %")

    print("\nwhat each passive measure buys (three layers, 1000 W/m^2, 25 C air):")
    base = cell_temperature([1.86, 1.22, 0.74], h=5.0, eps=0.85)
    for label, kw in (("better emitter, 0.85 -> 0.97", dict(h=5.0, eps=0.97)),
                      ("still air -> light breeze", dict(h=15.0, eps=0.85)),
                      ("both", dict(h=15.0, eps=0.97)),
                      ("a perfect cold sky (drop 60 K)", dict(h=5.0, eps=0.97, sky_drop=60.0))):
        t = cell_temperature([1.86, 1.22, 0.74], **kw)
        print(f"   {label:32s}: {t - 273.15:5.1f} C ({t - base:+5.1f} K), efficiency "
              f"{tt.eff([1.86, 1.22, 0.74], t) * 100:.1f} % ({(tt.eff([1.86, 1.22, 0.74], t) - tt.eff([1.86, 1.22, 0.74], base)) * 100:+.2f} points)")
