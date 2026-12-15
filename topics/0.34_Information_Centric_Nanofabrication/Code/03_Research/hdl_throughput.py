"""Hydrogen depassivation lithography on silicon: how much faster than moving atoms one by one? (topic 0.34, 2026-12-15)

Question (one sentence): at the write speeds reported for STM hydrogen depassivation lithography (HDL) on
hydrogen-covered silicon, what area per second does one tip pattern, and how does that change the build times of
the previous wave?

Physics in words, before the numbers:
- HDL does not carry atoms. The tip removes the hydrogen that caps the silicon surface, leaving bare sites that
  later take a dopant gas or a film only where the hydrogen is gone. So the tip writes a mask, and it can sweep
  a line in one pass instead of stopping at every atom.
- Reported (search results): Zyvex wrote a 500 nm pattern in under five minutes, and one high-bias mode ran at
  10 V, 0.5 nA and 20 nm/s; depassivation efficiency is about ten times higher near 30 V (a patent). The
  atom-precise mode, which removes single hydrogens and repairs mistakes, is far slower: about 10 s per
  dangling bond to repassivate (Achal et al., Nature Communications).
- The line width of the fast mode is not in the results. Taking 2-5 nm is an AI choice. Area rate = speed x width.
- Expected (AI guess, before the run): the fast mode is a few hundred times faster per site than moving vacancies
  one by one, so a 1 mm^2 patterned area takes one tip centuries rather than hundreds of thousands of years; still
  far too slow for bulk, fine for devices of a few micrometres.

Nearest field model: serial-write throughput (speed times width), as for electron-beam lithography. Not
UET-distinct.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from probe_placement_time import SI_AREAL, YEAR, rate  # noqa: E402

LINE_SPEED = 20.0          # nm/s, high-bias mode
WIDTHS = (2.0, 5.0)        # nm, AI choice
SITES_PER_NM2 = SI_AREAL * 1e-18  # Si(100):H sites per nm^2 [recall]
REPASSIVATION_S = 10.0     # s per dangling bond, atom-precise repair


def area_rate(width):
    return LINE_SPEED * width  # nm^2/s


def main():
    vac = (rate(5.0), rate(2.0))
    print(f"Sites per nm^2 on Si(100):H: {SITES_PER_NM2:.2f}")
    for w in WIDTHS:
        a = area_rate(w)
        sites = a * SITES_PER_NM2
        print(f"  width {w:.0f} nm: {a:5.0f} nm^2/s = {sites:5.0f} sites/s, "
              f"{sites / vac[1]:5.0f}-{sites / vac[0]:5.0f}x the kilobyte-memory rate")

    print("\nOne tip, patterned area:")
    for label, nm2 in (("1 um^2 (a small quantum device)", 1e6), ("100 um x 100 um", 1e10), ("1 mm^2", 1e12)):
        t = [nm2 / area_rate(w) for w in WIDTHS]
        print(f"  {label:32s}: {t[1] / 3600:.3g}-{t[0] / 3600:.3g} h = {t[1] / YEAR:.3g}-{t[0] / YEAR:.3g} years")

    print(f"\nAtom-precise repair at {REPASSIVATION_S:.0f} s per dangling bond: {1 / REPASSIVATION_S:.1f} sites/s, "
          f"{(1 / REPASSIVATION_S) / vac[1]:.2f}-{(1 / REPASSIVATION_S) / vac[0]:.2f}x the kilobyte-memory rate")

    print("\nChecks:")
    # The 500 nm pattern in under five minutes: at 20 nm/s a single 500 nm pass takes 25 s, so the reported
    # pattern held at most about 12 such passes, consistent with a small area, not a contradiction.
    print(f"  one 500 nm line at 20 nm/s: {500 / LINE_SPEED:.1f} s; passes in 5 min: {300 / (500 / LINE_SPEED):.1f}")
    print(f"  area rate linear in width: {area_rate(4.0) / area_rate(2.0):.12f}")


if __name__ == "__main__":
    main()
