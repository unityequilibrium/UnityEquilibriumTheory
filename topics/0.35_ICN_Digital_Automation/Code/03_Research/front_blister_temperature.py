"""Can the front be kept hot enough not to blister? (topic 0.35, 2026-12-15)

Question (one sentence): against measured hydrogen-blistering thresholds in tungsten, does the trip dose at 0.01 c
blister a cold front, how hot does the gas itself make the front, and what power would hold it above the
temperature where blisters stop forming?

Physics in words, before the numbers:
- Implanted hydrogen blisters a surface only if it stays trapped. Above a temperature it diffuses out faster than
  it gathers, and blisters stop forming: for keV protons in tungsten, about 700-800 K (search results).
- Measured tungsten thresholds (search results): keV H or D blister at 1e18-1e20 cm^-2; 18 keV H3+ gave bubbles
  at 5.6e17 and blisters at 1e19; 80 keV H2+ blistered from 2e17. The trip dose is 2e18 (previous wave).
- The gas stream also heats the front: power per area = n v (0.5 m_p v^2). The front sheds it only by radiation,
  so its temperature follows from eps sigma T^4. The density comes from the trip column over the path length,
  so it matches the previous wave.
- Expected (AI guess, before the run): the gas heats the front only to tens of kelvin, far below 700 K, so a
  passive front blisters within the dose range; holding 800 K takes kilowatts per square metre.

Nearest field model: radiative equilibrium plus the fusion-materials blistering data. Not UET-distinct.
Emissivity 0.3 for polished tungsten and 0.9 for a black coating are [recall].
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from trip_erosion_at_001c import COLUMN_TRIP  # noqa: E402

SIGMA = 5.670374419e-8
C = 2.99792458e8
M_P = 1.67262192e-27
LY = 9.4607e15
PATH_M = 4.37 * LY
V = 0.01 * C
THRESHOLDS = {"80 keV H2+ blisters": 2e17, "18 keV bubbles": 5.63e17, "keV range low": 1e18,
              "18 keV H3+ blisters": 1e19, "keV range high": 1e20}
T_ANNEAL = 800.0


def gas_power(n_m3):
    return n_m3 * V * 0.5 * M_P * V ** 2


def radiative_temperature(p, eps):
    return (p / (eps * SIGMA)) ** 0.25


def main():
    n = COLUMN_TRIP * 1e4 / PATH_M  # m^-3
    print(f"Mean density from the trip column: {n / 1e6:.3f} cm^-3")
    p = gas_power(n)
    for eps in (0.3, 0.9):
        print(f"  gas heating {p * 1000:.2f} mW/m^2 -> front at {radiative_temperature(p, eps):.1f} K (eps {eps})")
    print("\nTrip dose 2e18 cm^-2 against tungsten thresholds:")
    for name, d in THRESHOLDS.items():
        print(f"  {name:22s} {d:.2e}: dose / threshold = {COLUMN_TRIP / d:.2f}")
    for eps in (0.3, 0.9):
        need = eps * SIGMA * T_ANNEAL ** 4
        print(f"\nHolding {T_ANNEAL:.0f} K with eps {eps}: {need / 1000:.1f} kW per m^2 of front")
    print("\nChecks:")
    print(f"  power returns temperature: {radiative_temperature(0.9 * SIGMA * T_ANNEAL ** 4, 0.9):.6f} K")
    print(f"  gas power scales as n: {gas_power(2 * n) / gas_power(n):.12f}")


if __name__ == "__main__":
    main()
