# Where would 57.5 % faster plant growth get its energy, and can sound supply it? (2026-12-13)

Topic 0.30 is one of the author's future ideas (0.27-0.39). Its README says acoustic stimulation and nano-fertiliser
make plants grow 57.5 % faster in 30 days, from `Code/03_Research/Research_Metabolic_Hacking.py`; the oxygen-ring
simulation reuses the same number as `metabolic_hacking_gain = 0.575`. This note checks the energy budget.
AI work in autonomous mode. Level: none (sandbox, L0). Topic 0.22's plant line stays paused; this note does not
resume it.

## Physics in words first

- A plant's dry mass is stored sunlight: leaves turn a small share of the light they absorb into sugar, and the rest
  becomes heat and evaporated water. More growth on the same field needs either more light or a higher share stored.
- Field crops store about 1 % of the sunlight over a season; the theoretical ceilings are 4.6 % for C3 plants and
  6.0 % for C4 plants [recall]. So a 57.5 % gain is not forbidden by energy: it would raise 1 % to about 1.6 %.
- Sound carries very little power. Even if a plant could turn sound into sugar (it has no pathway for that), a loud
  sound gives a tiny fraction of what sunlight gives. Sound could act only as a signal that changes how the plant
  uses light, water or nutrients.
- Extreme cases: in the dark no sound grows a plant; under good light, water and nutrients, the limit is the plant's
  own photosynthesis.

## Where 57.5 % comes from

- The legacy script draws two logistic curves with typed parameters, caps 100 and 150, rates 0.2 and 0.4 per day.
  At day 30 they give 95.3 and 150.0, a ratio of 1.575. The number is the ratio of the typed caps, not an outcome
  of a growth model (`LEGACY_UNREVIEWED`).

## Numbers (script `Code/03_Research/growth_energy_budget.py`)

| Quantity | Value |
| --- | --- |
| Power stored as biomass at 1 % of 200 W/m^2 | 2.0 W/m^2 |
| Same with +57.5 % | 3.15 W/m^2 (1.57 % efficiency; ceilings 4.6 / 6.0 %) |
| Sound at 80 / 100 / 120 dB | 1e-4 / 1e-2 / 1 W/m^2 |
| Share of the extra growth power that sound could carry | 0.0087 % / 0.87 % / 87 % |

120 dB is near the threshold of pain for people. Insolation and efficiencies are marked [recall] and should be
checked against sources.

## What this means

- Sound cannot be the energy source of a 57.5 % gain. Any real effect would have to be a signal, and reported
  sound effects on plant growth would have to be checked against controlled studies [recall]; that is the next step.
- The author's goal (faster, denser growth) stays open by the routes the field uses: more light per leaf, CO2
  enrichment, better water and nutrient supply, and engineering photosynthesis itself (for example faster recovery
  from light protection, or photorespiration bypasses [recall]). Not UET-distinct: energy conservation and
  photosynthesis limits.
