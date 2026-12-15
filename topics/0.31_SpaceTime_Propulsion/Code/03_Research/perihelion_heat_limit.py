"""How close to the Sun can an Oberth burn be made before the heat shield fails? (topic 0.31, 2026-12-15)

Question (one sentence): with a heat shield like Parker Solar Probe's, what is the closest perihelion its
materials allow, and how much of the earlier wave's 26.7 km/s (a 1 km/s burn at 3 solar radii) survives there?

Physics in words, before the numbers:
- A flat shield facing the Sun absorbs a share alpha of the sunlight and radiates from its hot face with
  emissivity epsilon. Sunlight falls as 1/r^2, so the face temperature is T = T_sun (alpha/epsilon)^(1/4)
  (R_sun / r)^(1/2): it rises as one over the square root of the distance.
- Parker Solar Probe flies at 9.86 R_sun [recall; search did not confirm the figure] with a sun-facing
  temperature of about 1370 degC, and its shield was tested to 1650 degC (NASA, search results). Its coating
  lowers alpha/epsilon below 1. Here alpha/epsilon is taken from Parker's own pair (distance, temperature):
  a calibration, used only to move along the same curve, not as evidence.
- The Oberth gain depends on the escape speed at perihelion, which falls as r^(-1/2), so a farther perihelion
  costs speed, but only slowly.
- Expected (AI guess, before the run): 3 R_sun needs near 2700 degC on the shield, beyond the tested carbon-
  carbon; the tested limit allows about 7 R_sun, where the 1 km/s burn gives about 21-22 km/s, so most of the
  earlier wave's figure survives.

Nearest field model: radiative equilibrium of a sun-facing plate and the Oberth effect (Newtonian). Not
UET-distinct.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from geodesic_energy_budget import R_SUN, oberth_v_inf  # noqa: E402

T_SUN = 5772.0          # K, effective temperature [recall]
PARKER_R = 9.86         # R_sun [recall]
PARKER_T = 1370 + 273.15
TEST_LIMIT = 1650 + 273.15


def face_temperature(r_over_rsun, ratio):
    return T_SUN * ratio ** 0.25 * (1 / r_over_rsun) ** 0.5


def ratio_from_parker():
    return (PARKER_T / (T_SUN * (1 / PARKER_R) ** 0.5)) ** 4


def closest_perihelion(t_limit, ratio):
    return (T_SUN / t_limit) ** 2 * ratio ** 0.5


def main():
    ratio = ratio_from_parker()
    print(f"alpha/epsilon implied by Parker (1370 degC at {PARKER_R} R_sun): {ratio:.3f}")
    print(f"black plate (ratio 1) at {PARKER_R} R_sun would be {face_temperature(PARKER_R, 1.0) - 273.15:.0f} degC\n")
    for r in (3, 5, 7, 9.86, 20):
        print(f"  {r:5.2f} R_sun: shield face {face_temperature(r, ratio) - 273.15:6.0f} degC")
    r_min = closest_perihelion(TEST_LIMIT, ratio)
    print(f"\nClosest perihelion at the 1650 degC test limit: {r_min:.2f} R_sun")
    for r in (3.0, r_min, PARKER_R):
        vi, ve = oberth_v_inf(1.0, r * R_SUN)
        print(f"  1 km/s burn at {r:5.2f} R_sun: escape speed {ve:5.0f} km/s, v_inf {vi:5.2f} km/s = {vi / 4.740:.2f} AU/yr")
    keep = oberth_v_inf(1.0, r_min * R_SUN)[0] / oberth_v_inf(1.0, 3 * R_SUN)[0]
    print(f"Share of the 3 R_sun result kept at the test limit: {keep:.1%}")

    print("\nChecks:")
    print(f"  the curve returns Parker's point: {face_temperature(PARKER_R, ratio) - 273.15:.6f} degC")
    print(f"  at the closest perihelion the face is at the limit: {face_temperature(r_min, ratio) - 273.15:.6f} degC")
    # Stefan-Boltzmann: the plate at 1 au with ratio 1 is the familiar ~394 K subsolar point.
    print(f"  black plate at 1 au (215.03 R_sun): {face_temperature(215.03, 1.0):.1f} K (subsolar flat plate ~394 K)")


if __name__ == "__main__":
    main()
