"""Is the solar dive worth it, against a Jupiter flyby alone with the same 1 km/s? (topic 0.31, 2026-12-15)

Question (one sentence): for a craft arriving at Jupiter on a minimum-energy transfer from Earth, what solar
escape speed does a plain Jupiter flyby give, and a flyby with the 1 km/s burn spent at Jupiter's periapsis,
against the 11.0 km/s of the route that dives to 7.2 R_sun first (previous wave)?

Physics in words, before the numbers:
- A flyby does not change the craft's speed relative to Jupiter; it only turns its direction. Seen from the Sun,
  turning the relative velocity towards Jupiter's own motion adds speed. How far it can turn is limited by how
  close the craft may pass: sin(delta/2) = 1 / (1 + r_p v_inf^2 / mu_J).
- On a minimum-energy transfer the craft reaches Jupiter slower than Jupiter, so it arrives from behind, with
  its relative velocity pointing backwards. It cannot be turned all the way forwards.
- A 1 km/s burn at Jupiter's periapsis gains from the Oberth effect there too, but Jupiter's well, about
  42 km/s escape at 1.1 R_J, is much shallower than the Sun's at 7.2 R_sun, about 230 km/s.
- Expected (AI guess, before the run): a plain flyby gives about 6 km/s of solar escape speed, and a powered
  flyby about 8. The dive (11.0) wins, but it costs about two extra years of falling and a heat shield.
- Result (recorded after the run): the guess was WRONG both ways. A plain flyby from a minimum-energy arrival
  does not quite escape the Sun (18.39 against 18.46 km/s). The same 1 km/s spent at Jupiter's periapsis gives
  13.8-15.4 km/s, MORE than the solar dive's 11.0, with no heat shield and no two-year fall. The burn raises
  the relative speed from 5.6 to 12.1 km/s, and the turn then points it forwards.

Values [recall]: Jupiter mu 1.26687e8 km^3/s^2, radius 71492 km, orbit 5.204 au; closest pass 1.1 R_J
(AI choice). Nearest field model: patched conics (Voyager and Ulysses mission design). Not UET-distinct.
Orbits circular and coplanar.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geodesic_energy_budget import MU_SUN  # noqa: E402
from solar_dive_budget import AU, ORBITS, BURN, dive  # noqa: E402

MU_J = 1.26687e8
R_J = 71492.0
RP_J = 1.1 * R_J


def arrival():
    r1, r2 = ORBITS["Earth"] * AU, ORBITS["Jupiter"] * AU
    a = (r1 + r2) / 2
    v_aph = math.sqrt(MU_SUN * (2 / r2 - 1 / a))
    v_j = math.sqrt(MU_SUN / r2)
    return v_j, v_j - v_aph  # Jupiter speed, relative speed (arrives from behind)


def exit_speed(v_j, v_inf, r2):
    s = 1 / (1 + RP_J * v_inf ** 2 / MU_J)
    delta = 2 * math.asin(s)
    # incoming relative velocity points backwards (angle 180 deg to Jupiter's motion); turn by delta
    ang = math.pi - delta
    v_helio = math.sqrt(v_j ** 2 + v_inf ** 2 + 2 * v_j * v_inf * math.cos(ang))
    v_esc = math.sqrt(2 * MU_SUN / r2)
    return delta, v_helio, v_esc, math.sqrt(max(v_helio ** 2 - v_esc ** 2, 0.0))


def main():
    r2 = ORBITS["Jupiter"] * AU
    v_j, v_inf = arrival()
    print(f"Jupiter speed {v_j:.2f} km/s; arrival relative speed {v_inf:.3f} km/s (from behind)")
    d, vh, ve, vx = exit_speed(v_j, v_inf, r2)
    print(f"Plain flyby at {RP_J / R_J:.1f} R_J: turn {math.degrees(d):.1f} deg, heliocentric {vh:.2f} km/s "
          f"(escape {ve:.2f}), solar exit {vx:.2f} km/s")
    vp = math.sqrt(v_inf ** 2 + 2 * MU_J / RP_J)
    v_inf2 = math.sqrt((vp + BURN) ** 2 - 2 * MU_J / RP_J)
    d2, vh2, _, vx2 = exit_speed(v_j, v_inf2, r2)
    print(f"Powered flyby ({BURN} km/s at periapsis, speed there {vp:.1f}): relative {v_inf2:.3f} km/s, "
          f"turn {math.degrees(d2):.1f} deg, heliocentric {vh2:.2f}, solar exit {vx2:.2f} km/s")
    # the turn happens half on the way in (v_inf) and half on the way out (v_inf2): split it
    half = (exit_speed(v_j, v_inf, r2)[0] + d2) / 2
    ang = math.pi - half
    vh3 = math.sqrt(v_j ** 2 + v_inf2 ** 2 + 2 * v_j * v_inf2 * math.cos(ang))
    print(f"  with the turn split between in and out legs ({math.degrees(half):.1f} deg): heliocentric {vh3:.2f}, "
          f"solar exit {math.sqrt(vh3 ** 2 - 2 * MU_SUN / r2):.2f} km/s")
    dv = dive(r2)
    print(f"Dive route from Jupiter (previous wave): solar exit {dv[6]:.2f} km/s after a {dv[3] / (365.25 * 86400):.2f} y fall")

    print("\nChecks:")
    print(f"  relative speed kept by the flyby (energy): in {v_inf:.6f}, out {math.sqrt(vp ** 2 - 2 * MU_J / RP_J):.6f} km/s")
    big = exit_speed(v_j, 1e-3, r2)[0]
    print(f"  turn angle tends to 180 deg as v_inf -> 0: {math.degrees(big):.4f} deg")


if __name__ == "__main__":
    main()
