"""How much of the front does the whole trip to alpha Centauri wear away at 0.01 c? (topic 0.35, 2026-12-15)

Question (one sentence): scaling the field's published erosion for a 0.2 c probe down to 0.01 c, how deep do
interstellar dust and gas wear the front over the whole path to alpha Centauri, and what besides erosion matters?

Physics in words, before the numbers:
- The earlier wave sized a Whipple front for single grains. Over the whole trip the front also meets a steady
  rain of tiny grains and gas atoms; what matters is the column swept, not any single hit.
- Hoang, Lazarian, Burkhart and Loeb (2017, ApJ; search results): at 0.2 c, dust erodes about 0.5 mm per
  hydrogen column of 3e17 cm^-2, and the gas column to alpha Centauri is about 2e18 cm^-2; gas damages quartz to
  about 0.1 mm, much less for graphite.
- How the dust damage scales with speed is not given. Crater volume in hypervelocity impacts grows roughly with
  the impact energy (v^2); a weaker, momentum-like scaling (v) is the generous bound. Both are shown; neither is
  a fit.
- Gas at 0.01 c: a proton carries 0.5 m_p v^2 = 47 keV. At that energy it does little sputtering, but it stops
  a fraction of a micrometre inside and stays there. Implanted hydrogen gathers into bubbles and blisters once
  the dose passes about 1e17-1e18 per cm^2 [recall, unverified]; the trip dose is 2e18. That is a separate
  failure mode from erosion.
- Expected (AI guess, before the run): dust erosion over the trip of tens of micrometres at 0.01 c, far below the
  earlier wave's sheet spacings; the gas dose sits at or above the blistering range, so surface flaking, not
  wear, is the thing to check.

Nearest field model: Hoang et al. 2017 scaled in speed; hypervelocity crater scaling. Not UET-distinct.
"""

ERODE_02C_MM = 0.5     # mm per 3e17 cm^-2 at 0.2 c
COLUMN_REF = 3e17
COLUMN_TRIP = 2e18     # cm^-2 to alpha Centauri
V_RATIO = 0.01 / 0.2
M_P_KEV = 938272.0     # proton rest energy in keV
BLISTER_DOSE = (1e17, 1e18)  # cm^-2 [recall]


def dust_erosion_mm(power):
    return ERODE_02C_MM * (COLUMN_TRIP / COLUMN_REF) * V_RATIO ** power


def main():
    at_02c = dust_erosion_mm(0)
    print(f"Dust erosion over the trip at 0.2 c (Hoang et al. scaled by column): {at_02c:.2f} mm")
    print(f"At 0.01 c, energy scaling (v^2): {dust_erosion_mm(2) * 1000:.1f} um; momentum scaling (v): {dust_erosion_mm(1) * 1000:.0f} um")
    e_p = 0.5 * M_P_KEV * 0.01 ** 2
    print(f"\nProton energy at 0.01 c: {e_p:.1f} keV")
    print(f"Trip hydrogen dose {COLUMN_TRIP:.0e} cm^-2 against a blistering range of {BLISTER_DOSE[0]:.0e}-{BLISTER_DOSE[1]:.0e}: "
          f"{COLUMN_TRIP / BLISTER_DOSE[1]:.0f}-{COLUMN_TRIP / BLISTER_DOSE[0]:.0f}x the threshold")
    years = 4.37 / 0.01
    print(f"Trip time at 0.01 c: {years:.0f} years; dose reached after {years * BLISTER_DOSE[0] / COLUMN_TRIP:.0f}-"
          f"{years * BLISTER_DOSE[1] / COLUMN_TRIP:.0f} years")

    print("\nChecks:")
    print(f"  power 0 returns the 0.2 c column-scaled value: {dust_erosion_mm(0) / (ERODE_02C_MM * COLUMN_TRIP / COLUMN_REF):.12f}")
    print(f"  proton at 0.2 c by the same formula: {0.5 * M_P_KEV * 0.2 ** 2 / 1000:.2f} MeV (non-relativistic; relativistic 19.35 MeV)")


if __name__ == "__main__":
    main()
