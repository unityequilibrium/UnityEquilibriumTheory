"""How much evaporation does a raised reef mesh cut by itself? Screenhouse wind data against the tolerable share d*.

Question (one sentence): with wind under a raised shade screen measured in agricultural screenhouses, is the
cover's direct cut of evaporation d below the tolerable share d* found in the previous wave?

Physics in words, before the numbers:
- At a fixed humidity deficit the bulk formula makes evaporation proportional to wind speed U, so a screen that
  keeps a fraction u of the outside wind cuts that part of evaporation by about 1 - u. This is the direct share d.
- Trapped humid air under the screen adds to d (sign: more suppression, so worse). The free-convection floor at
  low wind subtracts from it (evaporation does not stop when the wind does). Neither is sized here, so
  d = 1 - u is a first estimate with both corrections named.
- Screenhouse data from search: about 25 % of ambient wind in the upper region of a 50-mesh pepper screenhouse
  (sonic anemometer), and a reduction of about 35 % in a large banana screenhouse (lecture summary, lower
  weight). So u from 0.25 to 0.65, and d from 0.35 to 0.75 for a raised screen.
- A floating cover leaves almost no air moving between the fabric and the water, so for it the reservoir totals
  (70-80 % for floating disks) stay the best estimate.
- Expected sign (AI guess, before the run): an open, raised aluminised or white screen is just inside d* at the
  low-suppression end and outside at the high end; a floating white mesh fails.

Nearest field model: the bulk aerodynamic formula and screenhouse micrometeorology (pepper screenhouse sonic
anemometry; Moller et al. 2004 on evapotranspiration under screens). Not UET-distinct.

Scale caveat (AI note): a reef cover of hundreds of metres to kilometres has far more fetch than a screenhouse,
so the wind inside may fall further than the screenhouse values. These are not reef data.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reef_cooling_residence import Q_SUN, steady_drop  # noqa: E402
from reef_shade_cloth_heat_path import CLOTHS, removed_fraction, share_to_water  # noqa: E402
from reef_cover_evaporation_penalty import LE_CASES, d_star, need_w_m2  # noqa: E402

U_RANGE = (0.25, 0.65)          # inside/outside wind, screenhouse data
FLOATING_D = (0.70, 0.80)       # reservoir floating disks, total cut used as the estimate
TAU_H, DEPTH = 22.0, 2.0


def d_raised(u):
    return 1.0 - u


def net_drop(removed_w, d, le):
    net = removed_w - d * le
    return steady_drop(net, TAU_H, DEPTH) if net >= 0 else -steady_drop(-net, TAU_H, DEPTH)


def main():
    need = need_w_m2()
    d_lo, d_hi = d_raised(U_RANGE[1]), d_raised(U_RANGE[0])
    print(f"Raised screen direct share d = 1 - u: {d_lo:.2f} (u {U_RANGE[1]}) to {d_hi:.2f} (u {U_RANGE[0]})")
    print(f"Floating cover d from reservoir totals: {FLOATING_D[0]:.2f} to {FLOATING_D[1]:.2f}\n")
    for mount, (dl, dh) in (("raised", (d_lo, d_hi)), ("floating", FLOATING_D)):
        g = share_to_water(mount)
        print(f"{mount}:")
        for name, (r, t) in CLOTHS.items():
            removed = removed_fraction(r, t, g) * Q_SUN
            parts = []
            for le in LE_CASES:
                ds = d_star(removed, le, need)
                best = net_drop(removed, dl, le)
                worst = net_drop(removed, dh, le)
                parts.append(f"LE {le:.0f}: d* {ds:5.2f}, drop {best:+.2f} to {worst:+.2f} K")
            print(f"  {name:28s} " + " | ".join(parts))
    print("\n(Positive drop is cooling; negative means the cover warms the water.)")

    print("\nChecks:")
    # 1. With d = 0 the previous waves' cloth-only drop returns.
    r, t = CLOTHS["aluminised, 80 % blocking"]
    removed = removed_fraction(r, t, share_to_water("raised")) * Q_SUN
    print(f"  d = 0, aluminised raised: {net_drop(removed, 0.0, 120.0):.4f} K vs cloth-only {steady_drop(removed, TAU_H, DEPTH):.4f} K")
    # 2. At d = d* the drop is exactly the 1 K target.
    ds = d_star(removed, 120.0, need)
    print(f"  drop at d = d*: {net_drop(removed, ds, 120.0):.6f} K")
    # 3. Full wind (u = 1) gives no direct suppression.
    print(f"  d at u = 1: {d_raised(1.0):.1f}")


if __name__ == "__main__":
    main()
