"""Does shading starve the coral before it cools the water? A light budget against the heat budget.

Question (one sentence): at 2 m on a reef, is there a shade fraction that cools the water by 1 degC through
tidal flushing and still leaves the symbiotic algae enough light?

Physics in words, before the numbers:
- Sunlight does two things to a shallow reef. Its heat warms the water, and its visible part (PAR) feeds the
  algae inside the coral. Too much PAR on hot days damages the algae's photosynthesis, and that damage is
  part of how bleaching starts. A shade cloth cuts both by the same fraction f.
- Light falls off with depth as exp(-Kd z) (Lambert-Beer, the basis of the GBR benthic light model of
  Magno-Canto et al. 2019). At 2 m in clear reef water little light is lost, so a shallow coral starts with
  far more light than it needs.
- Three light lines from the field, all from search results:
    * about 1.1 mol photons/m^2/d already bleached corals in a sediment study (low-light harm);
    * 6 mol/m^2/d was used as a "potentially light-limiting" treatment (Acropora / Pachyseris study);
    * bleached corals moved from above 1500 to below 394 umol/m^2/s recovered quickly (Brown et al. 2000,
      as cited in Tagliafico et al. 2022), taken here as the peak light below which photo-damage is relieved.
- The heat side comes from the previous wave (reef_cooling_residence.py). Shading removes f * Q_SUN of
  absorbed heat, and that is converted to a steady drop with the residence time and the air-exchange cap.
- AI expectation, written before the run: the last log entry worried that shading would starve the coral
  before it cooled the water. My guess is the opposite at 2 m: light is plentiful, so the lower bound on f
  comes from heat and the upper bound from light, and a window exists at long residence times.

Nearest field model: Lambert-Beer benthic PAR (Magno-Canto et al. 2019) plus the shading literature reviewed in
Tagliafico et al. 2022, which gives no single minimum shade and notes species differ (Ellis et al. 2024:
30 % shade helped A. divaricata, not A. kenti). Not UET-distinct: this is a light and heat budget only.

Values: surface DLI 45 mol/m^2/d and peak 2000 umol/m^2/s on a clear tropical summer day, Kd = 0.10 /m
for clear reef water, and 0.20 /m for a turbid case, are [recall]. A white, reflective shade cloth is an
AI assumption; a dark cloth absorbs the sunlight at the surface and much of that heat still enters the water.
"""
import math
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reef_cooling_residence import Q_RADIATIVE, Q_SUN, SITES, steady_drop  # noqa: E402

DLI_SURFACE = 45.0     # mol photons/m^2/d, clear tropical summer [recall]
PEAK_SURFACE = 2000.0  # umol photons/m^2/s at noon [recall]
DLI_HARM = 1.1         # mol/m^2/d, low-light bleaching (sediment study)
DLI_LIMIT = 6.0        # mol/m^2/d, "potentially light-limiting" treatment
PEAK_RELIEF = 394.0    # umol/m^2/s, recovery after moving to shade (Brown et al. 2000)
DEPTH = 2.0            # m
TARGET = 1.0           # K, the bleaching margin used in the previous wave [recall]


def benthic(surface, kd, z, f):
    """Light at depth z under a shade fraction f: Lambert-Beer times the light the cloth lets through."""
    return surface * (1.0 - f) * math.exp(-kd * z)


def max_shade_for(surface, threshold, kd, z):
    """Largest shade fraction that keeps the benthic light at or above the threshold."""
    return max(0.0, 1.0 - threshold / (surface * math.exp(-kd * z)))


def min_shade_for_peak(kd, z):
    """Smallest shade fraction that brings the noon peak down to the relief level."""
    return max(0.0, 1.0 - PEAK_RELIEF / (PEAK_SURFACE * math.exp(-kd * z)))


def min_shade_for_cooling(tau_h, z, with_radiative):
    """Smallest f with steady_drop(f*Q_SUN [+ Q_RADIATIVE]) >= TARGET, by a fine scan (None if never)."""
    for i in range(0, 1001):
        f = i / 1000.0
        q = f * Q_SUN + (Q_RADIATIVE if with_radiative else 0.0)
        if steady_drop(q, tau_h, z) >= TARGET - 1e-12:
            return f
    return None


def main():
    print("Light at 2 m with no shade:")
    for kd in (0.10, 0.20):
        print(f"  Kd {kd:.2f}/m: DLI {benthic(DLI_SURFACE, kd, DEPTH, 0.0):5.1f} mol/m^2/d, "
              f"noon peak {benthic(PEAK_SURFACE, kd, DEPTH, 0.0):6.0f} umol/m^2/s")

    print("\nLight bounds on the shade fraction at 2 m:")
    for kd in (0.10, 0.20):
        print(f"  Kd {kd:.2f}: harm below {DLI_HARM} mol/d needs f > {max_shade_for(DLI_SURFACE, DLI_HARM, kd, DEPTH):.3f}; "
              f"light-limiting {DLI_LIMIT} mol/d at f > {max_shade_for(DLI_SURFACE, DLI_LIMIT, kd, DEPTH):.3f}; "
              f"noon peak below {PEAK_RELIEF:.0f} needs f >= {min_shade_for_peak(kd, DEPTH):.3f}")

    print("\nHeat bound: smallest shade for a 1 K steady drop at 2 m:")
    for label, tau in SITES.items():
        a = min_shade_for_cooling(tau, DEPTH, False)
        b = min_shade_for_cooling(tau, DEPTH, True)
        fmt = lambda v: "never" if v is None else f"{v:.3f}"
        print(f"  {label:32s} tau {tau:6.1f} h: shade alone {fmt(a)}, shade + radiative {fmt(b)}")

    print("\nWindow at Kd 0.10 (heat lower bound, light-limiting upper bound):")
    upper = max_shade_for(DLI_SURFACE, DLI_LIMIT, 0.10, DEPTH)
    relief = min_shade_for_peak(0.10, DEPTH)
    for label, tau in SITES.items():
        lo = min_shade_for_cooling(tau, DEPTH, False)
        if lo is None or lo > upper:
            print(f"  {label:32s}: no window by shade alone")
        else:
            print(f"  {label:32s}: f from {lo:.3f} to {upper:.3f}; photo-relief also met above {relief:.3f}")

    print("\nChecks:")
    # 1. Lambert-Beer identity: two 1 m layers equal one 2 m layer.
    one = benthic(benthic(DLI_SURFACE, 0.1, 1.0, 0.0), 0.1, 1.0, 0.0)
    two = benthic(DLI_SURFACE, 0.1, 2.0, 0.0)
    print(f"  layered vs direct light at 2 m: {one:.10f} vs {two:.10f}")
    # 2. The bound inverts the benthic formula: at f = max_shade the light equals the threshold.
    f = max_shade_for(DLI_SURFACE, DLI_LIMIT, 0.10, DEPTH)
    print(f"  light at the upper bound: {benthic(DLI_SURFACE, 0.10, DEPTH, f):.6f} mol/m^2/d (target {DLI_LIMIT})")
    # 3. Consistency with the previous wave: 1 K at 22 h needed 103 W/m^2; shade alone should need ~103/200.
    f22 = min_shade_for_cooling(22.0, DEPTH, False)
    print(f"  shade for 1 K at 22 h: {f22:.3f}, previous wave's 103 W/m^2 / {Q_SUN:.0f} = {103.0 / Q_SUN:.3f}")
    # 4. The peak-to-DLI ratio implies a day length: DLI / peak = effective full-sun hours.
    hours = DLI_SURFACE * 1e6 / PEAK_SURFACE / 3600.0
    print(f"  implied full-sun hours from the recalled pair: {hours:.2f} h (a half-sine 12 h day gives 7.64 h)")


if __name__ == "__main__":
    main()
