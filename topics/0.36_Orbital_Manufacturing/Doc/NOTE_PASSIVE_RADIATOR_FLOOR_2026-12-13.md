# How cold can a passive radiator at L2 get while rejecting a heat load? (2026-12-13)

`Doc/SPEC_Orbital_Foundry_v1.md` (topic 0.36) asks for "Passive Radiative Shields (3K base)" in deep space at L1-L2,
plus a 10 mK dilution refrigerator for 10.8 pm printing. This follows the throughput note of the same day. AI work
in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- In shadow, a surface cools by radiating to the sky. The sky is not at zero: the cosmic microwave background fills
  it at 2.725 K, so no passive surface goes below that.
- Near that floor the radiated power collapses as T^4: a surface at 3 K emits almost nothing more than it receives.
  So the question is not "how cold" alone but "how cold while carrying away the heat the factory makes".
- Real case: the JWST sunshield brings its instruments to about 40 K passively; its coldest instrument needs a
  mechanical cooler to reach about 7 K [recall].

## Numbers (script `Code/03_Research/passive_radiator_floor.py`)

Best case: black radiator, perfectly shaded from Sun, Earth and Moon.

| Radiator temperature | Net power per m^2 | Area to reject 1 W |
| --- | --- | --- |
| 3 K | 1.5e-6 W/m^2 | 6.8e5 m^2 (a square 827 m wide) |
| 10 K | 5.6e-4 W/m^2 | 1.8e3 m^2 (42 m) |
| 40 K | 0.15 W/m^2 | 6.9 m^2 (2.6 m) |
| 77 K | 2.0 W/m^2 | 0.5 m^2 |

## What this means

- A 3 K passive base cannot carry away even one watt without a radiator almost a kilometre across, and a printer
  with a million heads and a dilution refrigerator dissipates far more than a watt. The 3 K figure is a typed
  target (`LEGACY_UNREVIEWED`).
- The field's route is staged: passive radiators to tens of kelvin, then mechanical coolers (cryocoolers) to a few
  kelvin, then a dilution or adiabatic demagnetisation stage for millikelvin, each stage dumping its heat into the
  warmer stage above [recall]. A foundry would follow the same route. Not UET-distinct: Stefan-Boltzmann radiation.
