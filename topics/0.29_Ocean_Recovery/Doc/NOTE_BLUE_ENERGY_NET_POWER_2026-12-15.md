# Blue energy after pumping: the best channel gap (2026-12-15)

Question: once the work of pumping river and sea water through the channels is paid, which gap gives the most net power per m^2 of membrane, and how much is left?

Script: `Code/03_Research/blue_energy_net_power.py`. Sandbox, no claim. Not UET-distinct: laminar slit flow and the previous wave's reverse-electrodialysis gross power.

## Physics
- A thinner channel lowers the resistance, so gross power rises.
- Pumping power grows as v^2/h, so it rises too.
- The flow cannot be slow, because each m^3 of river water carries only 0.756 kWh. A channel that uses more than a share u of it turns the river water salty, so the minimum speed rises as the gap closes.
- Together, pumping grows roughly as 1/h^3 and wins below a few tens of micrometres.

## Results (L = 0.10 m, u = 0.3, no spacer)
| Gap | Gross | Speed | Pumping | Net |
|---|---|---|---|---|
| 10 um | 19.30 | 47.3 cm/s | 267.97 | -248.67 W/m^2 |
| 20 um | 14.81 | 18.1 cm/s | 19.74 | -4.93 W/m^2 |
| 50 um | 8.73 | 4.3 cm/s | 0.44 | 8.29 W/m^2 |
| 100 um | 5.18 | 1.3 cm/s | 0.02 | 5.16 W/m^2 |

Best gap:
- 26-54 um, depending on u (0.3 or 0.6) and on a spacer pressure factor (1 or 4).
- Net power at the best gap: 7.0-11.3 W/m^2.
- Pumping takes 13-16 % of gross there.

## Reading
- Even after pumping, the ideal ceiling is about 7-11 W/m^2. The legacy 1000 W/m^2 stays about 100 times out of reach.
- The field runs at 100-200 um with spacers and gets 1-2.5 W/m^2. The gap between that and this ceiling is in what this model sets to ideal: imperfect selectivity, the spacer's shadow on the membrane, and membrane resistance above 1 ohm cm^2.
- The AI guess written before the run (best gap a few tens of micrometres, pumping 10-30 % of gross) matched.

## Checks
- The pumping formula equals dp*Q/A from Poiseuille exactly (0.0120000000 W/m^2).
- At the minimum speed the used share is exactly 0.300000000000.
- Doubling u quarters the pumping (ratio 4.000000000000).

## Values
- Viscosity is [recall].
- Path length 0.10 m, u, and the spacer factor are AI choices.
