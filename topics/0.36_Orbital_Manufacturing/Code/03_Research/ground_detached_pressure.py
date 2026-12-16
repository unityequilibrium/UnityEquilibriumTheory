"""Can ground growth match the orbit's wall-free crystals by controlling gas pressure? (topic 0.36, 2026-12-15)

Question (one sentence): during terrestrial detached Bridgman growth, how much of the capillary pressure scale
that holds the gap is used up by the shrinking hydrostatic head of the melt, and does the field's ground
result match the flight result?

Physics in words, before the numbers:
- The melt is held off the wall by a meniscus at the gap. The meniscus can carry a pressure difference of
  order sigma / e, where e is the gap width. In practice the window of stable detachment is narrower than this
  and set by the wetting angles, so sigma / e is the scale, not the window.
- On the ground the melt's own weight, rho g h, adds to that balance. As the crystal grows, h shrinks and this
  term drifts from rho g h0 to zero, so the gas pressure difference has to track it. In orbit the drift is a
  millionth as large (previous wave).
- The field (NASA search results): gaps of 10-50 um; stable detachment only over a narrow range of pressure
  difference; ground-grown detached Ge and Ge-Si show etch-pit density about two orders of magnitude below
  wall-contact growth; terrestrial detachment is "frequently successful". Flight detached Ge (Croll et al.)
  gave about one order of magnitude fewer dislocations.
- Expected (AI guess, before the run): the drift uses about 5-25 % of the capillary scale, so active pressure
  control on the ground is feasible. The orbit's edge is that control is not needed, not a better crystal.

Values [recall]: liquid Ge density 5600 kg/m^3, surface tension 0.6 N/m. The melt height h0 = 5 cm is an AI
choice. Nearest field model: Young-Laplace meniscus balance in detached Bridgman (Duffar et al.).
Not UET-distinct.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from microgravity_melt_convection import G0, RHO, SIGMA, H  # noqa: E402

GAPS_UM = (10.0, 30.0, 50.0)


def head_drift(g_factor, h=H):
    return RHO * G0 * g_factor * h


def capillary_scale(gap_um):
    return SIGMA / (gap_um * 1e-6)


def main():
    for name, f in (("1 g", 1.0), ("1e-6 g", 1e-6)):
        d = head_drift(f)
        print(f"Head drift over a {H * 100:.0f} cm melt at {name}: {d:.4g} Pa")
        for gap in GAPS_UM:
            print(f"  gap {gap:4.0f} um: capillary scale {capillary_scale(gap) / 1000:5.1f} kPa, drift / scale = {d / capillary_scale(gap):.3g}")
    h_equal = capillary_scale(GAPS_UM[-1]) / (RHO * G0)
    print(f"\nMelt height at which the 1 g drift equals the capillary scale of a {GAPS_UM[-1]:.0f} um gap: {h_equal * 100:.0f} cm")
    print("\nField defect reductions (search results): ground detached Ge/Ge-Si about 100x in etch-pit density; "
          "flight detached Ge about 10x in dislocations")

    print("\nChecks:")
    print(f"  drift linear in h: {head_drift(1.0, 2 * H) / head_drift(1.0, H):.12f}")
    print(f"  capillary scale times gap equals sigma: {capillary_scale(30.0) * 30e-6:.12f} N/m")


if __name__ == "__main__":
    main()
