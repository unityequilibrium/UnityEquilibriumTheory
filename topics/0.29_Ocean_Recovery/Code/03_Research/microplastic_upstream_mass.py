"""Is microplastic upstream really more concentrated than in the garbage patch? Mass data against the break-even.

Question (one sentence): using mass-based measurements (pyrolysis GC-MS) in a river, in sewage and in raw drinking
water, how far above the garbage patch's 5 mg/m^3 do upstream sources sit, and does that make filtering pay?

Physics in words, before the numbers:
- The previous wave found that filtering costs dp / (eta c) per kilogram, and that breaking even with the
  plastic's own energy needs concentrations 3x (towed coarse net) to 714x (membrane) the patch. It then said
  the lever is upstream, assuming upstream water is that much more concentrated. That assumption was not
  checked.
- Mass measurements say otherwise (search results): 1 ug/L = 1 mg/m^3, and
    Ob River (Novosibirsk), 100 um mesh: 0.47-2.96 mg/m^3;
    sewage entering two treatment plants: 11.28-26.23 mg/m^3, leaving them 0.71-1.75 mg/m^3 (93 % removal);
    a TED-GC/MS study of effluent: 6.5-51.8 mg/m^3 (different method);
    raw drinking water: 9.63 and 50.6 mg/m^3.
  These span about 0.1x to 10x the patch, not 3-714x.
- So concentration is not what makes upstream work. What does is that sewage and drinking water are already
  pumped and filtered for another purpose, so the marginal energy of catching their plastic is close to zero.
  For a river or the open sea, nobody pumps the water anyway, and the energy per kilogram is of the same order.
- AI expectation, before the run: the previous wave's stated reason (higher concentration) was wrong; the
  correct reason is "already pumped". Recorded as a wrong AI inference in the previous wave.

Comparability caveat: size cutoffs differ. The patch figure counts 0.05-0.5 cm pieces by trawl, the Ob figure
pieces above 100 um, and the plant and drinking-water figures include much smaller particles. The ratios below
are order-of-magnitude only. Not UET-distinct.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from microplastic_filter_energy import AREAL_LOAD, E_PLASTIC, METHODS, SAMPLED_DEPTH, breakeven_conc, energy_per_kg  # noqa: E402

PATCH = AREAL_LOAD / SAMPLED_DEPTH  # kg/m^3
SOURCES = {  # name: (low, high) in mg/m^3
    "Ob River, >100 um": (0.47, 2.96),
    "treatment plant inflow": (11.28, 26.23),
    "treatment plant outflow": (0.71, 1.75),
    "effluent, TED-GC/MS": (6.5, 51.8),
    "raw drinking water": (9.63, 50.6),
}


def main():
    print(f"Patch (previous wave): {PATCH * 1e6:.1f} mg/m^3\n")
    print("Ratio to the patch:")
    for name, (lo, hi) in SOURCES.items():
        print(f"  {name:24s}: {lo / (PATCH * 1e6):6.2f}x to {hi / (PATCH * 1e6):6.2f}x")

    print("\nDoes any source reach break-even if the water had to be moved for this purpose alone?")
    for mname, (dp, eta) in METHODS.items():
        need = breakeven_conc(dp, eta) * 1e6  # mg/m^3
        hits = [n for n, (lo, hi) in SOURCES.items() if hi >= need]
        print(f"  {mname:26s}: needs {need:8.1f} mg/m^3; sources at or above it (high end): {hits or 'none'}")

    print("\nEnergy per kg for a pumped fine mesh (10 kPa) at each source's high end, if pumped for this alone:")
    dp, eta = METHODS["pumped fine mesh"]
    for name, (lo, hi) in SOURCES.items():
        e = energy_per_kg(dp, eta, hi * 1e-6)
        print(f"  {name:24s}: {e / 3.6e6:7.1f} kWh/kg = {e / E_PLASTIC:5.1f}x the plastic's energy")

    print("\nChecks:")
    # 1. Unit identity: 1 ug/L equals 1 mg/m^3.
    print(f"  1 ug/L in mg/m^3: {1e-6 / 1e-3 * 1e3:.1f}")
    # 2. The two plants' removal reproduces the quoted 93 %: 1 - out/in.
    print(f"  removal plant A {1 - 1.75 / 26.23:.3f}, plant B {1 - 0.71 / 11.28:.3f} (quoted about 0.93)")
    # 3. Energy scales as 1/c: tenfold concentration, tenfold less energy.
    print(f"  energy ratio c vs 10c: {energy_per_kg(dp, eta, 1e-6) / energy_per_kg(dp, eta, 1e-5):.12f}")


if __name__ == "__main__":
    main()
