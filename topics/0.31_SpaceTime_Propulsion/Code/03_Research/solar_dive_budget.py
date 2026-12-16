"""The cost of getting down to 7.2 solar radii, and the full route out. (topic 0.31, 2026-12-15)

Question (one sentence): starting on Earth's, Jupiter's or Pluto's orbit, how much speed must be cancelled to dive
to the heat-shield limit of 7.2 R_sun, how long the fall takes, and what a 1 km/s burn there then gives on the
way out?

Physics in words, before the numbers:
- A spacecraft on a planet's orbit already moves sideways at that planet's orbital speed. To fall close to the
  Sun it must lose almost all of it; what is left sets the perihelion. Angular momentum fixes the speed allowed
  at the start: v_a = v_circ sqrt(2 r_p / (r_1 + r_p)).
- Far from the Sun the orbital speed is small, so less must be cancelled: the dive is cheapest from far out,
  but the fall (half an ellipse) takes longest.
- A Jupiter flyby can supply the cancellation for free, since one flyby can turn the velocity by up to about
  42.6 km/s (earlier wave); this is how early solar-probe designs dived to the Sun.
- Starting bound rather than from rest at infinity, the speed at perihelion is a little less than escape speed,
  so the exit speed after the burn is slightly below the earlier wave's figure.
- Expected (AI guess, before the run): about 23 km/s to cancel from Earth, about 12 from Jupiter's orbit, under
  5 from Pluto's; fall times about 2 months, 2 years and 40-45 years; exit speeds a little below 21.5 km/s.
- Result (recorded after the run): the exit-speed part of the guess was WRONG. A start bound to the Sun arrives
  below escape speed by about mu/(r_1 v_esc), and the burn must first make up that deficit, which the Oberth
  effect does not shrink: from Earth's orbit the 1 km/s burn does not escape at all (226.4 against 230.2 km/s),
  from Jupiter's it leaves at 11.0 km/s, and only from Pluto's does it come close to the earlier 21.5 (20.4).

Nearest field model: two-body Kepler orbits and the Oberth effect. Not UET-distinct. Orbits taken circular.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geodesic_energy_budget import MU_SUN, R_SUN  # noqa: E402

AU = 1.495978707e8  # km
YEAR = 365.25 * 86400
R_P = 7.20 * R_SUN  # heat-shield limit, previous wave
ORBITS = {"Earth": 1.0, "Jupiter": 5.204, "Pluto": 39.48}  # au [recall]
BURN = 1.0  # km/s


def dive(r1):
    v_circ = math.sqrt(MU_SUN / r1)
    v_a = v_circ * math.sqrt(2 * R_P / (r1 + R_P))
    a = (r1 + R_P) / 2
    fall = math.pi * math.sqrt(a ** 3 / MU_SUN)
    v_p = v_a * r1 / R_P  # angular momentum
    v_esc = math.sqrt(2 * MU_SUN / R_P)
    v_inf = math.sqrt(max((v_p + BURN) ** 2 - v_esc ** 2, 0.0))
    return v_circ, v_a, v_circ - v_a, fall, v_p, v_esc, v_inf


def main():
    print(f"Perihelion {R_P / R_SUN:.2f} R_sun, burn {BURN} km/s at perihelion\n")
    for name, r_au in ORBITS.items():
        vc, va, cancel, fall, vp, ve, vi = dive(r_au * AU)
        print(f"  from {name:7s} ({r_au:6.2f} au): orbital {vc:6.2f} km/s, allowed {va:6.3f}, cancel {cancel:6.2f} km/s; "
              f"fall {fall / YEAR:6.2f} y; perihelion speed {vp:6.1f} (escape {ve:.1f}); exit {vi:5.2f} km/s = {vi / 4.740:.2f} AU/yr")

    print("\nChecks:")
    # 1. Energy: v_p from angular momentum must match vis-viva.
    r1 = ORBITS["Jupiter"] * AU
    _, va, _, _, vp, _, _ = dive(r1)
    vis = math.sqrt(va ** 2 + 2 * MU_SUN * (1 / R_P - 1 / r1))
    print(f"  perihelion speed, angular momentum {vp:.9f} vs energy {vis:.9f} km/s")
    # 2. Kepler: an ellipse with a = 1 au has a full period of one year.
    print(f"  period at a = 1 au: {2 * math.pi * math.sqrt(AU ** 3 / MU_SUN) / YEAR:.6f} y")
    # 3. Start at infinity limit: as r1 grows the exit speed tends to the earlier sqrt(2 v_esc dv + dv^2).
    ve = math.sqrt(2 * MU_SUN / R_P)
    far = dive(1e6 * AU)[6]
    print(f"  exit from 1e6 au {far:.4f} vs from infinity {math.sqrt(2 * ve * BURN + BURN ** 2):.4f} km/s")


if __name__ == "__main__":
    main()
