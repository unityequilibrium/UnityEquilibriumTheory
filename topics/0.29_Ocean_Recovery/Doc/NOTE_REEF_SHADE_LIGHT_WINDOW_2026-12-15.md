# Shade against light at 2 m: is there a window? (2026-12-15)

Question: at 2 m on a reef, is there a shade fraction that cools the water by 1 degC through tidal flushing and still leaves the symbiotic algae enough light?

Script: `Code/03_Research/reef_shade_light_window.py`. Sandbox, no claim. Not UET-distinct: Lambert-Beer benthic light plus the previous wave's heat budget.

## Light lines (from search results)
- About 1.1 mol photons/m^2/d bleached corals in a sediment study (low-light harm).
- 6 mol/m^2/d was a "potentially light-limiting" treatment (Acropora / Pachyseris study).
- Bleached corals moved from above 1500 to below 394 umol/m^2/s recovered quickly (Brown et al. 2000, as cited in Tagliafico et al. 2022).
- Tagliafico et al. 2022 give no single minimum shade; most studies used more than 50 %. Ellis et al. 2024 found that 30 % shade helped *A. divaricata* but not *A. kenti*.

## Results at 2 m (surface 45 mol/m^2/d and a 2000 umol/m^2/s peak [recall]; Kd 0.10 /m [recall])
| Bound on the shade fraction f | f |
|---|---|
| light falls below 1.1 mol/d (harm) | above 0.970 |
| light falls below 6 mol/d (light-limiting) | above 0.837 |
| noon peak falls below 394 umol/m^2/s (photo-relief) | 0.759 or more |
| 1 K by shade alone, 22 h residence (Lizard Island 2016) | 0.517 or more |
| 1 K by shade alone, 240 h (calm) | 0.150 or more |
| 1 K, Dongsha lagoon 8.6 h | shade alone never; with the radiative coating 0.821 |
| 1 K, Dongsha crest 3.6 h | never |

Window at Lizard Island in 2016: f from 0.52 to 0.84, and above 0.76 the shade also brings the peak light into the photo-relief range. A turbid case (Kd 0.20) moves the upper bound only to 0.80.

## Reading
- The worry in the last log entry, that shade would starve the coral before it cooled the water, does not hold at 2 m. The AI expectation written before the run (light is plentiful, so heat sets the lower bound and light the upper bound) matched the result.
- The 76-84 % band does two jobs: it cuts heat and it cuts the light that damages the algae. The field treats the second as a protective route in its own right.
- Where the water is flushed fast (Dongsha crest), shading cannot hold 1 K at all. The window exists only where water stays a day or more, the same split as the previous wave.

## Limits
- A white reflective cloth is an AI assumption. A dark cloth absorbs the sunlight at the surface, and much of that heat still enters the water.
- The recalled surface pair implies 6.25 full-sun hours, against 7.64 for a half-sine 12 h day. That 18 % mismatch is the size of the uncertainty on the photo-relief bound.
- The thresholds come from different species and studies. Species differ (Ellis et al. 2024). Duration effects (weeks of shade) are not in these numbers.
- Checks: two 1 m layers equal one 2 m layer exactly; the bound inverts the formula (6.000000 at f = 0.837); shade for 1 K at 22 h is 0.517 against the previous wave's 103/200 = 0.515.
