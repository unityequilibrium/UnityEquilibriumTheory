"""Where would 57.5 % faster plant growth get its energy, and can sound supply it? (topic 0.30, 2026-12-13).

1. Recompute the legacy 57.5 %: Research_Metabolic_Hacking.py compares two typed logistic curves at day 30,
   100 / (1 + exp(-0.2 (t - 15))) against 150 / (1 + exp(-0.4 (t - 7))).
2. Power stored as biomass: mean insolation times a solar-to-biomass efficiency; field crops near 1 %, theoretical
   ceilings 4.6 % (C3) and 6.0 % (C4) [recall].
3. Sound intensity at a level L dB, I = 1e-12 * 10^(L/10) W/m^2, against that stored power.
Inputs marked [recall] must be checked against sources. Not UET-distinct: energy conservation and photosynthesis
efficiency limits. Note: Doc/NOTE_GROWTH_ENERGY_BUDGET_2026-12-13.md.
"""
import numpy as np

INSOLATION = 200.0          # W/m^2, day-night mean on a field [recall]
EFF_FIELD, EFF_C3, EFF_C4 = 0.01, 0.046, 0.060  # solar-to-biomass efficiencies [recall]

def logistic(t, cap, k, t0):
    return cap / (1 + np.exp(-k * (t - t0)))

def sound_intensity(level_db):
    return 1e-12 * 10 ** (level_db / 10)

if __name__ == "__main__":
    trad, uet = logistic(30, 100, 0.2, 15), logistic(30, 150, 0.4, 7)
    print(f"legacy day-30 biomass {trad:.1f} vs {uet:.1f}: +{(uet/trad-1)*100:.1f} % (ratio of typed caps 150/100)")
    stored = INSOLATION * EFF_FIELD
    print(f"stored as biomass at 1 %: {stored:.1f} W/m^2; at +57.5 %: {stored*1.575:.2f} W/m^2 "
          f"= {EFF_FIELD*1.575*100:.2f} % efficiency (ceilings C3 {EFF_C3*100:.1f} %, C4 {EFF_C4*100:.1f} %)")
    for db in (80, 100, 120):
        i = sound_intensity(db)
        print(f"sound at {db} dB: {i:.0e} W/m^2 = {i/(stored*0.575)*100:.2g} % of the extra 57.5 % growth power")
