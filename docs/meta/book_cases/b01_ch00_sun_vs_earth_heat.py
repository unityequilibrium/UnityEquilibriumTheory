"""Book 0.1 chapter 0, box 1: sunlight against internal heat, counted as work.

The chapter says absorbed sunlight (240 W/m2) is about 2,600 times the heat
leaving the interior. That compares heat. This script follows each side down to
the power that can move or lift rock. It tests nothing and is not evidence for
UET; the box text is b01_ch00_sun_vs_earth_heat_TH.md.

Run:  python docs/meta/book_cases/b01_ch00_sun_vs_earth_heat.py
Standard library only, no randomness, no downloads.
"""

G = 9.81  # m/s2
SECONDS_PER_YEAR = 3.156e7
EARTH_AREA = 5.10e14  # m2
SIGMA = 5.670e-8  # W/m2/K4
TW = 1e12

# --- measured inputs ---------------------------------------------------------
SOLAR_ABSORBED = 240.0  # W/m2, NASA CERES as cited by the chapter
INTERNAL_HEAT = 47 * TW  # W, +-2 TW, Davies & Davies 2010 (abstract)
SURFACE_T = 288.0  # K, global mean surface temperature (textbook value)
RUNOFF = 45_900e9  # m3/yr, +-4,400 km3/yr, Rodell et al. 2015 (Fig. 2)
MEAN_LAND_HEIGHT = 797.0  # m, ETOPO1 (Eakins & Sharman 2012, as quoted in arXiv 1810.08658)
SEDIMENT = (12.6e12, 14.0e12, 17.8e12)  # kg/yr to the coast, Syvitski et al. 2005

# --- assumed inputs ----------------------------------------------------------
MANTLE_T = 980.0  # K, upper-mantle value used by Dyke et al. 2011 for their maximum
SOURCE_HEIGHT_HIGH = 3000.0  # m, if the carried rock starts in high mountains

# --- published model results, quoted not recomputed (Dyke, Gans & Kleidon 2011)
CIRCULATION = 900 * TW  # atmosphere, they cite Peixoto & Oort 1992
RUNOFF_MAX = 13 * TW
MANTLE_MAX = 12 * TW
UPLIFT_MAX = 1 * TW


def carnot(hot: float, cold: float) -> float:
    return 1.0 - cold / hot


def lift_power(mass_per_year: float, height: float) -> float:
    """Average power to raise a yearly mass through a height, in watts."""
    return mass_per_year * G * height / SECONDS_PER_YEAR


def results() -> dict:
    solar = SOLAR_ABSORBED * EARTH_AREA
    radiating_t = (SOLAR_ABSORBED / SIGMA) ** 0.25
    sun_ceiling = carnot(SURFACE_T, radiating_t) * solar
    water = lift_power(RUNOFF * 1000.0, MEAN_LAND_HEIGHT)
    rock_low = lift_power(min(SEDIMENT), MEAN_LAND_HEIGHT)
    rock_high = lift_power(max(SEDIMENT), SOURCE_HEIGHT_HIGH)
    return {
        "heat_ratio": solar / INTERNAL_HEAT,
        "solar_absorbed_tw": solar / TW,
        "radiating_temperature_k": radiating_t,
        "sun_engine_ceiling_tw": sun_ceiling / TW,
        "water_on_land_tw": water / TW,
        "water_share_of_ceiling": water / sun_ceiling,
        "internal_heat_tw": INTERNAL_HEAT / TW,
        "earth_engine_ceiling_tw": carnot(MANTLE_T, SURFACE_T) * INTERNAL_HEAT / TW,
        "rock_relift_low_tw": rock_low / TW,
        "rock_relift_high_tw": rock_high / TW,
    }


def main() -> None:
    r = results()
    print(f"heat ratio sun / interior            {r['heat_ratio']:10.0f}")
    print(f"effective radiating temperature (K)  {r['radiating_temperature_k']:10.1f}")
    print()
    print(f"{'step (TW)':38}{'sun side':>12}{'interior':>12}")
    rows = [
        ("1 heat", r["solar_absorbed_tw"], r["internal_heat_tw"]),
        ("2 second-law ceiling", r["sun_engine_ceiling_tw"], r["earth_engine_ceiling_tw"]),
        ("3 motion (Dyke et al.)", CIRCULATION / TW, MANTLE_MAX / TW),
    ]
    for name, sun, earth in rows:
        print(f"{name:38}{sun:12,.0f}{earth:12,.0f}")
    print(f"{'4 water held above the sea, ours':38}{r['water_on_land_tw']:12.1f}{'-':>12}")
    print(f"{'4 same, Dyke et al. upper limit':38}{RUNOFF_MAX / TW:12.0f}{'-':>12}")
    print(f"{'4 continental uplift, Dyke et al.':38}{'-':>12}{'<' + str(int(UPLIFT_MAX / TW)):>12}")
    print()
    print(f"water / sun-side ceiling             {r['water_share_of_ceiling']:10.5f}")
    print(
        "re-lifting the rock rivers carry (TW) "
        f"{r['rock_relift_low_tw']:.4f} to {r['rock_relift_high_tw']:.4f}"
    )


if __name__ == "__main__":
    main()
