# Keeping the front hot enough not to blister (2026-12-15)

Question: against measured hydrogen-blistering thresholds in tungsten, does the trip dose at 0.01 c blister a cold front, how hot does the gas make it, and what power would hold it above the temperature where blisters stop forming?

Script: `Code/03_Research/front_blister_temperature.py`. Sandbox, no claim. Not UET-distinct: radiative equilibrium and fusion-materials blistering data.

## Results
- Mean density from the trip column is 0.484 cm^-3. The gas stream heats the front by only 10.9 mW/m^2, which holds it at 21-28 K.
- Trip dose 2e18 cm^-2 against tungsten thresholds (search results):

| Threshold | Dose / threshold |
|---|---|
| 80 keV H2+ blisters, 2e17 | 10 |
| 18 keV bubbles, 5.6e17 | 3.6 |
| keV range, low end 1e18 | 2 |
| 18 keV H3+ blisters, 1e19 | 0.2 |
| keV range, high end 1e20 | 0.02 |

- The dose sits inside the measured range: past the bubble threshold, between the blister thresholds. The lab data were taken near room temperature or above. A front at 20-30 K traps hydrogen even more firmly, so the cold case leans towards blistering. This is an inference, not a measurement.
- Blisters stop forming above about 700-800 K. Holding 800 K takes 7.0 kW per m^2 with a polished front (eps 0.3) or 20.9 kW per m^2 with a black one (eps 0.9). That is far beyond anything the gas supplies.
- The AI guess before the run (front at tens of kelvin; kilowatts per m^2 to hold 800 K) matched.

## Reading
- A hot front is not a practical remedy at 0.01 c.
- The remaining options are a sacrificial outer layer that may flake, a porous or nanostructured surface that lets hydrogen escape, or a material with a higher threshold.
- No threshold data for graphite, beryllium or SiC turned up in the search.

## Checks
- The power-to-temperature inversion returns exactly 800 K.
- Gas heating is linear in density.
