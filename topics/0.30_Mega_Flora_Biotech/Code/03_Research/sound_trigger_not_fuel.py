"""Sound and plant growth: fuel or trigger? (topic 0.30, 2026-12-15)

Question (one sentence): if the reported effects of sound on plant growth are real, can the sound be supplying the
energy, or must it be acting as a signal, and how large can a signal's effect be?

Physics in words, before the numbers:
- Growth is stored chemical energy, and its only supply is absorbed light. Plants have no pathway that turns
  acoustic vibration into chemical energy; absorbed sound ends up as heat.
- So if sound is the fuel, its intensity must at least equal the extra power stored as biomass. If it is a
  signal (mechanosensing, gene expression, stomata), its energy does not matter, and the gain must come out of
  light the plant already receives but does not use.
- A signal's ceiling is therefore the plant's own headroom: from the field's roughly 1 % light-to-biomass
  efficiency up to the theoretical 4.6 % (C3) or 6.0 % (C4), and only if light, water and nitrogen are not
  already the limit.
- Expected size (AI guess, before the run): the fuel route needs about 120 dB, the pain threshold, all day; the
  signal route allows up to about 4-6 times field growth in principle, so a 57.5 % gain is not ruled out by
  energy, only unproven.

Evidence state (search results): reviews (Pagano and Del Prete 2024, Biology) describe effects that depend on
frequency, level, duration and setup; much of the cotton work used a commercial technology (PAFT); a 2026
systematic-review preprint of 404 publications (1928-2025, 2991 conditions) finds the dose parameters so
under-reported that a meta-analysis cannot be done. Not UET-distinct.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from growth_energy_budget import EFF_C3, EFF_C4, EFF_FIELD, INSOLATION, sound_intensity  # noqa: E402

LEGACY_GAIN = 0.575
PAIN_DB = 120.0      # [recall]
WORKPLACE_DB = 85.0  # 8 h exposure limit [recall]


def level_for_intensity(i):
    return 10 * math.log10(i / 1e-12)


def main():
    stored = INSOLATION * EFF_FIELD
    extra = stored * LEGACY_GAIN
    l_fuel = level_for_intensity(extra)
    print(f"Stored as biomass at 1 %: {stored:.2f} W/m^2; the legacy +57.5 % needs {extra:.2f} W/m^2 more")
    print(f"Sound level that would carry that power: {l_fuel:.1f} dB, all day "
          f"(pain threshold {PAIN_DB:.0f} dB, workplace limit {WORKPLACE_DB:.0f} dB)")
    print(f"At the workplace limit sound carries {sound_intensity(WORKPLACE_DB) / extra:.2e} of the extra power")

    print("\nSignal route: headroom from field efficiency to the theoretical ceilings")
    for name, ceiling in (("C3", EFF_C3), ("C4", EFF_C4)):
        print(f"  {name}: up to {ceiling / EFF_FIELD:.1f}x field growth; the legacy +57.5 % uses "
              f"{LEGACY_GAIN / (ceiling / EFF_FIELD - 1):.1%} of that headroom")

    print("\nChecks:")
    # 1. Inverse: the level found gives back the intensity.
    print(f"  intensity at {l_fuel:.4f} dB: {sound_intensity(l_fuel):.6f} vs {extra:.6f} W/m^2")
    # 2. Consistency with the 2026-12-13 wave: 100 dB carries 0.87 % of the extra power.
    print(f"  100 dB share of extra power: {sound_intensity(100) / extra:.2%} (earlier wave 0.87 %)")
    # 3. Every 10 dB is a factor 10 in intensity.
    print(f"  I(110)/I(100): {sound_intensity(110) / sound_intensity(100):.12f}")


if __name__ == "__main__":
    main()
