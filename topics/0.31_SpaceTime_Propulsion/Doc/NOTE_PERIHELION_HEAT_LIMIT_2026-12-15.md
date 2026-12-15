# How close the Oberth burn can be: the heat-shield limit (2026-12-15)

Question: with a heat shield like Parker Solar Probe's, what is the closest perihelion its materials allow, and how much of the earlier 26.7 km/s (1 km/s burn at 3 R_sun) survives?

Script: `Code/03_Research/perihelion_heat_limit.py`. Sandbox, no claim. Not UET-distinct: radiative equilibrium and the Oberth effect.

## Physics
- The face temperature of a sun-facing plate is T = T_sun (alpha/epsilon)^(1/4) (R_sun/r)^(1/2).
- alpha/epsilon is calibrated on Parker's own point (1370 degC at 9.86 R_sun [recall]), which gives 0.638. A black plate would sit at 1565 degC there. The calibration only moves along the same curve. It is not evidence.

## Results
| Perihelion | Shield face |
|---|---|
| 3 R_sun | 2706 degC |
| 5 R_sun | 2034 degC |
| 7 R_sun | 1677 degC |
| 9.86 R_sun | 1370 degC |

- At the 1650 degC test limit (NASA) the closest perihelion is 7.20 R_sun.
- A 1 km/s burn there gives v_inf = 21.48 km/s (4.53 AU/yr), against 26.73 km/s at 3 R_sun: 80.4 % of the earlier figure survives. Parker's own distance gives 19.86 km/s.
- 3 R_sun would need a shield about 1050 K hotter than the tested carbon-carbon.
- The AI guess before the run (about 2700 degC at 3 R_sun, about 7 R_sun at the limit, 21-22 km/s) matched.

## Checks
- The curve returns Parker's point and the test limit exactly.
- A black plate at 1 au gives 393.6 K, the familiar subsolar flat-plate value.

## Limits
- Only the steady face temperature is modelled. Conduction through the foam, transient heating and the spacecraft's dwell time are not.
- Getting to 7 R_sun from the outer solar system needs the tangential speed cancelled. Parker needed seven Venus flybys for that, and this wave does not size it.
- The 9.86 R_sun figure is [recall]; search confirmed the temperatures only.
