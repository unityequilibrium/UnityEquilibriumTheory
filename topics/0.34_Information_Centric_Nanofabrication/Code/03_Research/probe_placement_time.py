"""How long does atom-by-atom building take with a scanning probe? (topic 0.34, 2026-12-15)

Question (one sentence): at the measured speed of the best automated atom-by-atom assembly, how long would one
probe tip take to place the atoms of a chip-scale structure, and how many tips in parallel would one year need?

Physics in words, before the numbers:
- A scanning tunnelling microscope moves one atom (or one vacancy) at a time: it finds the site, positions the
  tip, applies a pulse, checks the result. Each step takes a fixed time, so the build time is the number of
  placements divided by the rate, with no shortcut from cleverness of the pattern.
- The best automated example found: the kilobyte atomic memory (Kalff et al. 2016, Nature Nanotechnology),
  8000 bits on chlorine-covered copper at 77 K in vacuum, written in "a few hours" (press summary, search
  results). Reading "a few" as 2-5 hours is an AI choice; it gives 0.44-1.1 placements per second per tip.
- The number of placements depends on what is built atom by atom. Three AI-chosen scales: one placed atom per
  transistor of a modern chip (1e10, as in single-dopant devices); a full monolayer over 1 mm^2 of silicon
  (6.8e12 [recall: 6.8e18 atoms/m^2 on Si(100)]); a full 1 mg of silicon (2.1e19).
- Expected (AI guess, before the run): one placement per transistor already takes centuries with one tip; a
  monolayer of 1 mm^2 takes about a hundred thousand years; parallel tips in the millions would be needed for
  anything chip-sized in a year, so the method is for prototypes and quantum devices, not bulk making.

Nearest field model: serial-write throughput, as for electron-beam lithography (rate times count). Not
UET-distinct. The legacy SAW trap was checked in the earlier wave (saw_trap_precision.py).
"""

BITS = 8000
HOURS = (2.0, 5.0)  # "a few hours", AI reading
YEAR = 365.25 * 86400
SI_AREAL = 6.8e18     # atoms/m^2 on Si(100) [recall]
SI_MOLAR, N_A = 28.0855e-3, 6.02214076e23  # kg/mol

TARGETS = {
    "one atom per transistor (1e10)": 1e10,
    "Si monolayer over 1 mm^2": SI_AREAL * 1e-6,
    "1 mg of silicon": 1e-6 / SI_MOLAR * N_A,
}


def rate(hours):
    return BITS / (hours * 3600)


def main():
    fast, slow = rate(HOURS[0]), rate(HOURS[1])
    print(f"Kilobyte memory: {BITS} placements in {HOURS[0]:.0f}-{HOURS[1]:.0f} h -> {slow:.2f}-{fast:.2f} per second per tip\n")
    for name, n in TARGETS.items():
        t_fast, t_slow = n / fast / YEAR, n / slow / YEAR
        tips_fast, tips_slow = n / fast / YEAR, n / slow / YEAR  # tips for one year = years with one tip
        print(f"  {name:32s} N = {n:.2e}: one tip {t_fast:.2e}-{t_slow:.2e} years; "
              f"tips for one year {tips_fast:.2e}-{tips_slow:.2e}")

    print("\nChecks:")
    print(f"  the kilobyte itself at the fast rate: {BITS / fast / 3600:.6f} h")
    print(f"  1 mg of Si in moles: {1e-6 / SI_MOLAR:.6e} mol")
    print(f"  doubling the count doubles the time: {(2e10 / fast) / (1e10 / fast):.12f}")


if __name__ == "__main__":
    main()
