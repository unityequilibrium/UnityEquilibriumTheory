"""How cold can a passive radiator at L2 get while rejecting a heat load? (topic 0.36, 2026-12-13).

The legacy SPEC_Orbital_Foundry_v1.md asks for "Passive Radiative Shields (3K base)" plus a 10 mK dilution stage.
1. A perfectly shaded black radiator facing deep space rejects sigma (T^4 - T_cmb^4) per square metre
   (T_cmb = 2.725 K); it can never go below T_cmb.
2. Radiator area needed to reject 1 W at 3, 10, 40 and 77 K (emissivity 1, no sunlight or Earth light: best case).
Not UET-distinct: Stefan-Boltzmann radiation. Note: Doc/NOTE_PASSIVE_RADIATOR_FLOOR_2026-12-13.md.
"""
SIGMA, T_CMB = 5.670374419e-8, 2.7255

def area_per_watt(t):
    return 1.0 / (SIGMA * (t ** 4 - T_CMB ** 4))

if __name__ == "__main__":
    for t in (3.0, 10.0, 40.0, 77.0):
        a = area_per_watt(t)
        print(f"{t:>4.0f} K: {SIGMA*(t**4-T_CMB**4):.2e} W/m^2, area for 1 W {a:.2e} m^2 (square side {a**0.5:.1f} m)")
