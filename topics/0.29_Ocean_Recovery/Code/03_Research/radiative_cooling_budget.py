"""Energy budget of passive radiative cooling on the sea surface (topic 0.29, 2026-12-13).

1. Upper bound on net cooling: blackbody emission of a 300 K surface inside the 8-13 um window, as if the sky were
   perfectly transparent there and opaque elsewhere at the surface temperature (dry clear sky; humid sea air gives less).
2. The legacy simulation's 0.8 K/h at 100 W/m^2 implies a water layer of only rho c d = P / rate.
3. Steady-state drop under a cooler: dT = P / lam, with lam the sea surface's total heat-exchange coefficient
   (sensible, latent and longwave feedback) taken as 20-40 W/m^2/K [recall].
4. Area needed to remove Earth's energy imbalance (about 1 W/m^2 over 5.1e14 m^2 [recall]) at the net cooling rate.
Not UET-distinct: Planck radiation and surface energy balance. Note: Doc/NOTE_RADIATIVE_COOLING_BUDGET_2026-12-13.md.
"""
import numpy as np
from scipy.integrate import quad

H, C, KB, SIGMA = 6.62607015e-34, 2.99792458e8, 1.380649e-23, 5.670374419e-8
RHO_C_WATER = 4.0e6  # J m^-3 K^-1 for sea water [recall]

def planck_hemispherical(lam_m, t):
    return 2 * np.pi * H * C ** 2 / lam_m ** 5 / np.expm1(H * C / (lam_m * KB * t))

def window_power(t=300.0, lo=8e-6, hi=13e-6):
    return quad(planck_hemispherical, lo, hi, args=(t,))[0]

if __name__ == "__main__":
    pw = window_power()
    print(f"300 K total {SIGMA*300**4:.0f} W/m^2, 8-13 um window {pw:.0f} W/m^2 ({pw/(SIGMA*300**4)*100:.0f} %)")
    d = 100.0 / (0.8 / 3600) / RHO_C_WATER
    print(f"legacy 0.8 K/h at 100 W/m^2 implies a water layer of {d*100:.0f} cm")
    for depth in (10.0, 50.0):
        t = RHO_C_WATER * depth * 12.0 / 100.0
        print(f"12 K from a {depth:.0f} m mixed layer at 100 W/m^2, no reheating: {t/86400:.0f} days")
    for lam in (20.0, 40.0):
        print(f"steady drop at 100 W/m^2 with lam {lam:.0f}: {100/lam:.1f} K; 12 K needs {12*lam:.0f} W/m^2")
    area = 1.0 * 5.1e14 / 100.0
    print(f"area to remove 1 W/m^2 globally at 100 W/m^2: {area/1e12:.1f} million km^2 ({area/3.6e14*100:.1f} % of ocean)")
