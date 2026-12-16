"""Where does the sunlight a shade cloth stops actually go? Reflective against dark, floating against raised.

Question (one sentence): does a shade cloth remove heat from the reef water in proportion to how much light it
blocks, or only in proportion to how much it reflects?

Physics in words, before the numbers:
- Sunlight hitting the cloth splits three ways: reflected (r), absorbed in the cloth (a), passed through (t),
  with r + a + t = 1. Reflected light leaves the system. Transmitted light reaches the water and the coral.
- Absorbed light becomes heat in the cloth, and the cloth sheds that heat to whatever it touches. A cloth
  lying on the water touches water on one side, and water carries heat away far better than air, so nearly
  all of that heat goes into the reef water anyway. A cloth raised above the water sheds most of it to the
  moving air and the sky.
- So the heat the cloth removes is r + a * (1 - g), where g is the share of absorbed heat that reaches the
  water. The light the coral keeps is t. The previous wave's "shade fraction f" was silently both at once.
- Expected sign and size (AI guess, written before the run): a floating black cloth removes almost no heat,
  since only its few per cent of reflection leaves; a floating white cloth removes about its reflectance; a
  raised cloth of any colour removes most of what it blocks.
- Unmodelled, with sign: a cloth on the water also blocks evaporation, which is the reef surface's main heat
  loss, so a floating cloth can warm the water. This is a heat path in the opposite direction; its size
  depends on how much vapour the mesh passes, which is not known here.

Nearest field model: a linearised surface energy balance for a thin sheet (the same balance as the panel in
topic 0.37's passive_cooling_balance.py). Not UET-distinct.

Values [recall] or AI choices: heat transfer cloth-to-water when floating 500 W/m^2/K; cloth to moving air
10 W/m^2/K per face; linearised long-wave radiation 6 W/m^2/K per face; reflectances 0.05 (black), 0.60
(white mesh), 0.80 (aluminised). The 0.517 heat target and the 0.163 light floor come from the previous wave.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reef_cooling_residence import Q_SUN, steady_drop  # noqa: E402

H_WATER = 500.0  # W/m^2/K, cloth lying on water [recall]
H_AIR = 10.0     # W/m^2/K, cloth face to moving air [recall]
H_RAD = 6.0      # W/m^2/K, linearised long-wave per face [recall]
HEAT_TARGET = 0.517   # removed fraction for 1 K at a 22 h residence (previous wave)
LIGHT_FLOOR = 0.163   # transmitted fraction that keeps 6 mol/m^2/d at 2 m (previous wave)
TAU_H = 22.0
DEPTH = 2.0

CLOTHS = {  # name: (reflectance, transmittance), absorption is the rest
    "black, 80 % blocking": (0.05, 0.20),
    "white mesh, 80 % blocking": (0.60, 0.20),
    "aluminised, 80 % blocking": (0.80, 0.20),
}


def share_to_water(mount):
    """g: the share of heat absorbed in the cloth that ends up in the reef water."""
    if mount == "floating":
        to_water = H_WATER
        to_away = H_AIR + H_RAD
    elif mount == "raised":
        to_water = H_RAD            # the underside only radiates to the water below
        to_away = 2 * H_AIR + H_RAD  # both faces to moving air, top face to the sky
    else:
        raise ValueError(mount)
    return to_water / (to_water + to_away)


def removed_fraction(r, t, g):
    a = 1.0 - r - t
    if a < -1e-12:
        raise ValueError("r + t > 1")
    return r + a * (1.0 - g)


def main():
    for mount in ("floating", "raised"):
        g = share_to_water(mount)
        print(f"{mount}: share of absorbed heat reaching the water g = {g:.3f}")
        for name, (r, t) in CLOTHS.items():
            rem = removed_fraction(r, t, g)
            drop = steady_drop(rem * Q_SUN, TAU_H, DEPTH)
            heat_ok = rem >= HEAT_TARGET
            light_ok = t >= LIGHT_FLOOR
            print(f"  {name:28s}: blocks {1 - t:.2f} of light, removes {rem:.3f} of heat, "
                  f"drop {drop:.2f} K at 22 h, heat {'ok' if heat_ok else 'short'}, light {'ok' if light_ok else 'short'}")

    print("\nSmallest reflectance that meets the heat target at 80 % blocking:")
    for mount in ("floating", "raised"):
        g = share_to_water(mount)
        # removed = r + (0.8 - r)(1 - g) = 0.8(1 - g) + r g  ->  r = (target - 0.8(1 - g)) / g
        r_min = max(0.0, (HEAT_TARGET - 0.8 * (1 - g)) / g)
        print(f"  {mount}: r >= {r_min:.3f}")

    print("\nChecks:")
    # 1. A perfect mirror removes everything it blocks, whatever the mount.
    for mount in ("floating", "raised"):
        print(f"  mirror ({mount}): removed {removed_fraction(0.8, 0.2, share_to_water(mount)):.6f} (blocked 0.8)")
    # 2. With g = 1 (all absorbed heat to the water) only reflection counts.
    print(f"  g = 1, black: removed {removed_fraction(0.05, 0.20, 1.0):.6f} (reflectance 0.05)")
    # 3. With g = 0 the previous wave's assumption returns: removed equals blocked.
    print(f"  g = 0, black: removed {removed_fraction(0.05, 0.20, 0.0):.6f} (blocked 0.80)")
    # 4. Energy closes: reflected + absorbed-to-air + absorbed-to-water + transmitted = 1.
    r, t, g = 0.60, 0.20, share_to_water("floating")
    a = 1 - r - t
    print(f"  energy sum: {r + a * (1 - g) + a * g + t:.12f}")


if __name__ == "__main__":
    main()
