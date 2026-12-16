# How many degrees can passive cooling take off, and what is it worth? (topic 0.37, 2026-12-14)

Question: the temperature wave used a 65 C roof as the hot case. How hot does a panel actually get, how much can
passive measures cool it, and how many efficiency points does that buy?

## Physics in words
- A panel absorbs most of the sunlight that lands on it and turns only part into electricity. The rest is heat, which
  leaves by radiating to the sky and by the air carrying it away.
- It settles where absorbed minus electricity out equals radiated plus convected. The efficiency inside that balance
  depends on the same temperature, so both are solved together.
- Ordinary panel glass already emits at about 0.85 in the infrared, so a "radiative cooling" coating can only add the
  last slice.

## Method
Script: `Code/passive_cooling_balance.py`, with absorptivity 0.9, clear-sky temperature 20 K below air, convection
coefficients 5 (still air), 15 (light breeze) and 30 W/m^2K (windy) [all recall], and the efficiency taken from
tandem_temperature.py so the thermal and photovoltaic halves use one model.

Checks:
- radiated power at 338 K with emissivity 0.9 is 666 W/m^2 (arithmetic);
- independent check against the field's NOCT condition (800 W/m^2, 20 C air, light wind): this model gives 42.5 C,
  22.5 K above air, against the roughly 45 C and 25 K the field quotes [recall];
- turning the electrical output off makes a three-layer panel 21.6 K hotter, since that power then stays as heat.

## Numbers (1000 W/m^2, 25 C air)
| stack | still air | light breeze | windy |
|---|---|---|---|
| one layer, 1.26 eV | 70.6 C, 28.7 % | 49.6 C, 29.6 % | 39.3 C, 30.0 % |
| two layers | 61.7 C, 40.0 % | 44.3 C, 40.9 % | 36.1 C, 41.4 % |
| three layers | 56.8 C, 45.9 % | 41.5 C, 46.9 % | 34.5 C, 47.3 % |

What each passive measure buys (three layers, still air as the baseline at 56.8 C):

| measure | temperature | efficiency |
|---|---|---|
| better emitter, 0.85 -> 0.97 | -3.3 K | +0.21 points |
| still air -> light breeze | -15.3 K | +0.98 points |
| both | -16.5 K | +1.06 points |
| a perfect cold sky (20 K -> 60 K drop) | -16.4 K | +1.06 points |

## What it means
- The AI expectation before the numbers was right: convection sets the temperature, not emissivity. Raising the
  emitter from 0.85 to 0.97 is worth 3.3 K and about a fifth of a point, while letting air move across the panel is
  worth 15 K and a whole point. Even a perfect cold sky adds nothing once air is moving: with convection in charge,
  extra radiative capacity has little heat left to carry.
- This revises the previous wave: 65 C is a stagnant-air roof, not a mounted panel. A ventilated three-layer panel in
  a light breeze sits at 41.5 C and gives 46.9 %, which is inside the legacy 45-48 % band after all.
- So the corrected statement for the topic: three layers can hold the legacy band under real sunlight and ordinary
  mounting, provided the panel is ventilated. It is the one-layer "paint on a wall" reading that cannot, since one
  layer tops out at 30 % however cool it is kept.
- Practical order of the levers, largest first: number of layers (11.7 then 6.3 points), airflow (about 1 point),
  emitter coating (0.2 points).

## Status
Sandbox, no claim. Not UET-distinct; no UET equation enters. Convection coefficients, absorptivity and the sky drop
are field values from recall, and the sun is still a blackbody standing in for AM1.5G.
