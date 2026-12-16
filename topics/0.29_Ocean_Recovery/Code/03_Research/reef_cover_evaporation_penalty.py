"""How much of the sea's evaporative cooling can a shade cover take away before it stops cooling the reef?

Question (one sentence): once a cover's suppression of evaporation is counted, does any shade cloth still hold
reef water 1 degC cooler at a 22 h residence?

Physics in words, before the numbers:
- Evaporation is the tropical sea surface's main heat loss (latent heat dominates sensible heat over the ocean,
  Bowen ratio about 0.1). Its bulk form is LE = rho L C_E U (q_s(T) - q_a): it grows with wind speed U and with
  how much drier the air is than saturated air at the water's temperature.
- A cover cuts evaporation for two different reasons. (1) The water under it is cooler, so q_s(T) is lower.
  That is a consequence of the cooling and is already inside the previous waves' air-exchange cap (H_AIR,
  sensible plus latent). (2) The cover itself slows the wind at the surface and traps humid air. That is a
  new heat source for the water, of size d * LE, where d is the direct share of the suppression.
- Reservoir studies measure the total cut, (1) plus (2): about 85 % (Spain) and 90 % (Australia) under suspended
  shade cloth, about 70-80 % under floating disks. Those totals are an upper bound on d. Splitting them needs the
  wind under the cover, which is not known here, so the script does not guess d. It reports d*, the direct share
  at which the cooling just falls to the 1 K target, and compares it with the measured totals.
- Expected sign (AI guess, before the run): positive heat to the water, of order 100 W/m^2 if d were near the
  reservoir totals, which would wipe out most cloths. A cover keeps its cooling only if d* is well above zero.

Nearest field model: the bulk aerodynamic formula and the reservoir-cover literature (Martinez-Alvarez and
co-workers; floating-cover field study at ETH). Not UET-distinct.

Values: latent heat flux of the open reef surface 80, 120 and 150 W/m^2 [recall; the GBR heat-flux climatology
found by search gives only its 25 W/m^2 RMS error, not the mean]. Heat removed by each cloth comes from
reef_shade_cloth_heat_path.py; the 1 K need at 22 h and 2 m comes from reef_cooling_residence.py.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reef_cooling_residence import Q_SUN, steady_drop  # noqa: E402
from reef_shade_cloth_heat_path import CLOTHS, removed_fraction, share_to_water  # noqa: E402

TAU_H = 22.0
DEPTH = 2.0
TARGET = 1.0
LE_CASES = (80.0, 120.0, 150.0)  # W/m^2 [recall]
MEASURED_TOTAL = {"floating": (0.70, 0.80), "raised": (0.85, 0.90)}  # reservoir studies, total cut


def need_w_m2():
    """Net heat removal that gives the 1 K steady drop, by bisection on steady_drop."""
    lo, hi = 0.0, 2000.0
    for _ in range(200):
        mid = 0.5 * (lo + hi)
        if steady_drop(mid, TAU_H, DEPTH) >= TARGET:
            hi = mid
        else:
            lo = mid
    return hi


def d_star(removed_w, le, need):
    """Direct suppression share at which net removal removed_w - d*le equals need."""
    return (removed_w - need) / le


def main():
    need = need_w_m2()
    print(f"Net removal needed for 1 K at {TAU_H:.0f} h, {DEPTH:.0f} m: {need:.1f} W/m^2")
    for mount in ("floating", "raised"):
        g = share_to_water(mount)
        lo, hi = MEASURED_TOTAL[mount]
        print(f"\n{mount} (measured total evaporation cut {lo:.0%}-{hi:.0%}):")
        for name, (r, t) in CLOTHS.items():
            removed = removed_fraction(r, t, g) * Q_SUN
            cells = []
            for le in LE_CASES:
                ds = d_star(removed, le, need)
                cells.append("never" if ds < 0 else f"{ds:.2f}")
            print(f"  {name:28s}: removes {removed:6.1f} W/m^2; tolerable direct share d* at LE 80/120/150: "
                  + " / ".join(cells))

    print("\nIf d equalled the measured total (upper bound), net removal and drop at LE 120:")
    for mount in ("floating", "raised"):
        g = share_to_water(mount)
        lo, hi = MEASURED_TOTAL[mount]
        for name, (r, t) in CLOTHS.items():
            removed = removed_fraction(r, t, g) * Q_SUN
            net = removed - 0.5 * (lo + hi) * 120.0
            drop = steady_drop(max(net, 0.0), TAU_H, DEPTH) if net >= 0 else -steady_drop(-net, TAU_H, DEPTH)
            print(f"  {mount:8s} {name:28s}: net {net:7.1f} W/m^2, steady change {-drop:+.2f} K")

    print("\nChecks:")
    # 1. The bisection reproduces the previous wave's 103 W/m^2 at 22 h.
    print(f"  need at 22 h: {need:.2f} W/m^2 (previous wave quoted 103)")
    # 2. d* = 0 exactly where the cloth alone just meets the need.
    print(f"  d* at removed = need: {d_star(need, 120.0, need):.12f}")
    # 3. Linearity: halving LE doubles d*.
    a = d_star(160.0, 120.0, need)
    b = d_star(160.0, 60.0, need)
    print(f"  d*(LE 60) / d*(LE 120) = {b / a:.12f}")


if __name__ == "__main__":
    main()
