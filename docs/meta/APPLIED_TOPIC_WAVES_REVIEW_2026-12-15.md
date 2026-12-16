# Review sheet: applied-topic waves of 2026-12-14 and 2026-12-15

This is for the owner to review all the waves at once (autonomous mode, 2026-12-11).
- Branch: `claude/research/topic-waves-2026-12-14`, PR #123.
- No claims, no Test Cards and no level changes. Every wave is sandbox work and Not UET-distinct: the field's own physics, used to check figures typed into legacy code. Those figures are LEGACY_UNREVIEWED.

## Answers by topic
| Topic | Legacy figure | Answer from the waves |
|---|---|---|
| 0.37 photovoltaics | 45-48 % from a one-layer paint | one layer is capped at 30.5 %; three layers reach 47.6 %; records sit at 78-95 % of their own limits |
| 0.33 structural battery | Wh/kg as the measure | stiffness and above all strength decide; the 2024 layup loses mass when the part is strength-limited |
| 0.29 reef cooling | about 12 degC by radiative cooling | about 1 K (0.4-1.3 K) from a raised reflective screen where water stays a day; floating black covers warm the reef |
| 0.29 blue energy | 1000 W/m^2 | ideal ceiling 7-11 W/m^2 after pumping; the field reaches 1-2.5 |
| 0.29 microplastics | 99 % capture per pass | filtering costs 3-700x the plastic's energy wherever measured; river booms catch about 30 % |
| 0.30 sound and plants | +57.5 % growth | sound cannot be the fuel (120.6 dB all day); a signal effect is energy-allowed but unproven |
| 0.38 tardigrade protein | 99 % integrity at 1500 K | measured survival gives Ea 1.67 eV and a half-life of 3e-15 s at 1500 K |
| 0.39 living columns | trunks as house columns | mechanically fine; reliability needs about 16 columns, about 8 species, and regrowth under about 13 years or a backup |
| 0.31 solar Oberth | 26.7 km/s from a 1 km/s burn | the shield limit is 7.2 R_sun; a bound start gives no escape from Earth's orbit, 11 km/s from Jupiter's, 20.4 km/s from Pluto's after a 44-year fall |
| 0.34 atom-by-atom making | chip-scale atom printing | probe tips suit quantum prototypes (1 um^2 in hours); 1 mm^2 takes centuries per tip |
| 0.28 magic angle | acoustic alignment to 1.1 deg | the real target is local twist uniformity under about 0.05 deg; the measured 0.1 deg disorder sits at the flat-band edge |
| 0.35 front at 0.01 c | Whipple spacing | whole-trip dust wear is only 8-167 um; hydrogen blistering is the likely failure, and heating the front to avoid it takes 7-21 kW/m^2 |
| 0.36 microgravity crystals | 45 cm^-2 defect density | at 1e-6 g a 1 cm melt still has Peclet 9; the flight gains match wall-free growth, and ground detached Ge cuts etch pits about 100x, so orbit buys convenience, not a better crystal |
| 0.31 Jupiter route (follow-up) | solar dive from Jupiter | the same 1 km/s at Jupiter's periapsis gives 13.8-15.4 km/s, beating the dive's 11.0; a plain flyby from a minimum-energy arrival does not escape |
| 0.30 sound trial (follow-up) | +57.5 % growth | a real +57.5 % would show with 3-4 plants per group; 10 % needs about 100; scanning 10 frequencies gives 40 % false positives |
| 0.39 urban cooling | 2.8 degC | +20 to +93 points of canopy on published scalings; city-mean evaporative cooling 0.03-0.67 degC, so 2.8 degC is a shaded-street value |
| 0.39 waste to energy | 68 % conversion | 400 degC corrosion-limited steam caps electricity at a 53-55 % Carnot ceiling; plants reach 22-31 %; 68 % fits only total combined heat and power |
| 0.37 degradation | 0.35 %/yr "UV" | keeps 95.9 % of 25-year energy, better than every field median (0.48-1.1 %/yr); no outdoor rate exists for quantum-type cells |

## AI errors recorded in the waves
- 0.37: wide band gaps were expected to lose a smaller share per kelvin. They do not: all lose 0.13 %/K.
- 0.33: a stale 25 GPa value was used and then corrected.
- 0.29: a first run gave 10.6 K until an air-exchange cap was added. The microplastic wave gave a wrong reason for "upstream", which was corrected from mass data.
- 0.39: "more columns" was expected to fix a 21-year regrowth window. It makes failure more certain. The guess "four species suffice" was too optimistic.
- 0.31: exit speeds were expected near 21.5 km/s from every start. They are not.
- 0.28: the velocity at a 0.1 deg miss was expected to be a fifth of graphene's. It is 0.067.
- 0.31 follow-up: a plain Jupiter flyby was expected to give about 6 km/s and the solar dive to win. The flyby does not escape, and a powered flyby beats the dive.
- 0.39 urban cooling: every scaling was expected to need +60 to +90 points of canopy. The arid Phoenix scaling needs only +20.

## Pattern across the legacy profiles
- Three legacy figures mix two kinds of quantity: street-level against city-mean temperature (0.39), electricity against total energy use (0.39), and one cause (UV) against total degradation (0.37). Each figure looks plausible only under the reading the profile does not state.

## What needs the owner
- Nothing here needs an author decision for the physics.
- One README was edited: topic 0.29 gained one evidence-boundary line. No text was removed.
- Several values are [recall] and are marked in each note.
- The 0.27 aerosol direction was stopped by a safety classifier and abandoned. A partial file was deleted and never committed.
