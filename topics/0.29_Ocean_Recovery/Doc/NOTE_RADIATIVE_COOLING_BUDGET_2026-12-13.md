# Can passive radiative cooling lower a sea zone by 12 degC? (2026-12-13)

Topic 0.29 is one of the author's future ideas (0.27-0.39). Its README and `Doc/ANALYSIS_04_Energy_Cooling_Tech.md`
say a radiative-cooling membrane lowers water in a zone by about 12 degC with no electricity, from
`Code/03_Research/Research_Radiative_Cooling_Sim.py`. This note checks the energy budget. AI work in autonomous
mode. Level: none (sandbox, L0).

## Physics in words first

- Every warm surface radiates. Most of its infrared is absorbed and sent back by water vapour and CO2 in the air,
  but in the 8-13 um band the air is fairly clear, so that part escapes to cold space. A surface that emits
  strongly in that band and reflects sunlight cools below the air (passive radiative cooling).
- The power is limited by how much a 300 K body emits in that band. The water under the membrane has a large heat
  capacity, and the sea keeps re-warming it from the air, from evaporation balance and from mixing.
- So the temperature drop depends on how fast heat leaves against how fast the surroundings put it back.
- Extreme cases: a thin dish of water at night cools by several degrees (a known effect); an open ocean mixed
  layer tens of metres deep barely moves.

## Where 12 degC comes from

- The legacy script sets `cooling_rate = 0.8` K per hour and clips the drop at 12 K
  (`np.maximum(uet_water_temp, std_water_temp - 12)`). Both numbers are typed in; neither follows from a heat budget.
- At the 100 W/m^2 written in its own comment, 0.8 K/h means only 11 cm of water is being cooled.

## Numbers (script `Code/03_Research/radiative_cooling_budget.py`)

- Upper bound: a 300 K blackbody emits 459 W/m^2 in total and 148 W/m^2 (32 %) inside 8-13 um. Real net cooling
  under clear dry sky is lower, often quoted near 40-100 W/m^2 [recall], and humid sea air lowers it further.
- With no re-warming at all, removing 12 K from a mixed layer at 100 W/m^2 takes 56 days (10 m) or 278 days (50 m).
- With re-warming, the steady drop is P / lam. For lam = 20-40 W/m^2/K [recall] that is **2.5-5.0 K at 100 W/m^2**.
  A 12 K drop would need 240-480 W/m^2, above the 148 W/m^2 window ceiling.
- Global scale: removing Earth's energy imbalance (about 1 W/m^2 [recall]) at 100 W/m^2 would need 5.1 million km^2 of
  membrane, 1.4 % of the ocean.

## What this means

- 12 degC is `LEGACY_UNREVIEWED`. A local drop of a few kelvin under a covered zone is within physics.
- A floating sheet also shades the water. Blocking sunlight (about 150-200 W/m^2 averaged over the day [recall]) can
  do more than the radiative part, but the membrane must then reflect almost all sunlight or it heats itself.
- The author's goal (cool and protect a stressed sea zone, e.g. a reef) stays open with that honest scale.
  Field work exists on shading reefs and on radiative-cooling films [AI observation; not mapped].
- Not UET-distinct: Planck radiation and surface energy balance.

## Open

- Check lam, the clear-sky net cooling figures and the solar average against sources before any card.
- A reef-sized calculation (area, depth, tidal flushing) would turn this into a concrete design question.
