"""Living columns with the mortality of established trees, not planting cohorts. (topic 0.39, 2026-12-15)

Question (one sentence): if the column trees die at the rate of established, healthy trees rather than new
plantings, does adding columns become the remedy again, and how many are needed?

Physics in words, before the numbers:
- The previous wave found the rule: more columns help only while p, the chance that one tree dies inside a
  regrowth window, stays below the spare fraction (one half). p = 1 - (1 - m)^tau, so the regrowth time at which
  p reaches one half is ln 2 / -ln(1 - m), and it gets longer as mortality falls.
- Field values (search results; Hilbert et al. 2019 review): mature canopy trees in forests 1-3 % a year; stable,
  healthy urban trees 1.4 % (Syracuse, Nowak et al. 2004); street trees overall about 3.7 % with mortality
  highest in small trees (Oakland, Philadelphia, Type III curves); but trees above 77 cm diameter in Syracuse
  rose to 5.4 %, a U-shaped curve.
- Expected (AI guess, before the run): at 1-1.4 % the half-chance window is 50-70 years, so a 21-year regrowth
  sits well inside it and 8-16 columns bring the failure chance per window below one per cent.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from living_column_mortality import max_losses, p_die, p_fail  # noqa: E402

CASES = {"forest canopy, low": 0.010, "healthy urban (Syracuse)": 0.014,
         "forest canopy, high": 0.030, "very large urban (>77 cm)": 0.054}
WINDOWS = (8, 21)


def half_window(m):
    return math.log(0.5) / math.log(1 - m)


def main():
    for name, m in CASES.items():
        print(f"{name:27s} m {m:.1%}: p reaches 1/2 after {half_window(m):5.1f} y; "
              f"p(8 y) {p_die(m, 8):.3f}, p(21 y) {p_die(m, 21):.3f}")
    print("\nFailure chance per regrowth window (more than half the columns lost):")
    for name, m in CASES.items():
        for tau in WINDOWS:
            row = "  ".join(f"N{n}: {p_fail(n, p_die(m, tau)):.1e}" for n in (4, 8, 16, 24))
            print(f"  {name:27s} tau {tau:2d} y: {row}")

    print("\nChecks:")
    # 1. half_window is where p = 1/2.
    for m in (0.01, 0.054):
        print(f"  p at half window, m {m}: {p_die(m, half_window(m)):.12f}")
    # 2. At p exactly 1/2 and large even N, the failure chance approaches 1/2 from below
    #    (losing more than half is just under half the outcomes by symmetry).
    print(f"  p = 0.5, N = 400: {p_fail(400, 0.5):.4f}")
    print(f"  spare columns N = 16: {max_losses(16)}")


if __name__ == "__main__":
    main()
