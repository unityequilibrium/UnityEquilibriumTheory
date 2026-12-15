# Sound and plant growth: fuel or trigger? (2026-12-15)

Question: if reported effects of sound on plant growth are real, can sound be supplying the energy, or must it act as a signal, and how large can a signal's effect be?

Script: `Code/03_Research/sound_trigger_not_fuel.py`. Sandbox, no claim. Not UET-distinct: energy conservation and photosynthetic efficiency ceilings.

## Physics
- Growth is stored chemical energy, and its only supply is absorbed light. Absorbed sound becomes heat.
- Sound can therefore be fuel only if its intensity matches the extra stored power. Otherwise it is a signal, and the gain must come from light the plant already receives but does not use.

## Results
- The legacy +57.5 % needs 1.15 W/m^2 more stored power. As sound, that is 120.6 dB all day, above the pain threshold (120 dB [recall]). At the 85 dB workplace limit [recall], sound carries 2.75e-4 of it.
- The fuel route is ruled out.
- Signal route headroom, from the field's 1 % to the theoretical ceiling: up to 4.6x growth (C3) or 6.0x (C4). The legacy +57.5 % would use 16.0 % (C3) or 11.5 % (C4) of that headroom.
- Energy does not rule the gain out. It is possible only as a regulatory effect, and only where light, water and nitrogen are not already limiting.
- The AI guess written before the run (fuel needs about 120 dB; a signal is not ruled out by energy) matched.

## Evidence state (search)
- The reviews (Pagano and Del Prete 2024) report effects that depend on frequency, level, duration and setup.
- Much of the cotton work used a commercial technology (PAFT), so independent replication matters.
- A 2026 systematic-review preprint of 404 publications (2991 conditions) finds the dose parameters too under-reported for a meta-analysis.
- So whether the signal exists at a useful size is open. It is an experimental question with controls, not one energy can settle.

## Checks
- The inverse level returns 1.150000 W/m^2.
- 100 dB reproduces the earlier wave's 0.87 %.
- 10 dB is exactly a factor of 10 in intensity.

## Values
Insolation, efficiencies and the dB thresholds are [recall]. The 57.5 % is LEGACY_UNREVIEWED.
