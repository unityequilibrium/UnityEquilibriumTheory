# The Carnot ceiling on waste-to-electricity (2026-12-15)

Question: with the steam temperatures that chlorine corrosion allows in waste-fired boilers, what is the Carnot ceiling on electrical efficiency, how does the field's measured 20-30 % compare, and what would the legacy 68 % require?

Script: `Code/03_Research/waste_energy_ceiling.py`. Sandbox, no claim. Not UET-distinct: Carnot and Rankine with waste-specific corrosion limits. Condenser temperatures are [recall]. The 68 % is LEGACY_UNREVIEWED.

## Results
- Carnot ceiling, condenser 45 to 30 degC:

| Steam temperature | Carnot ceiling |
|---|---|
| 370 degC | 50.5-52.9 % |
| 400 degC (the corrosion limit for waste) | 52.7-55.0 % |
| 600 degC (coal-plant class) | 63.6-65.3 % |

- Measured net electrical efficiency (search) as a share of the 400 degC Carnot ceiling:

| Plant | Net electrical efficiency | Share of Carnot |
|---|---|---|
| Typical | 22 % | 40-42 % |
| Good | 28 % | 51-53 % |
| Best stand-alone (AEB) | 31 % | 56-59 % |

- 68 % electrical would need steam above 674 degC even at the Carnot limit. At a realistic 55 % of Carnot it would need a Carnot value of 124 %.

## Reading
- 68 % as electricity breaks the second law at any steam temperature waste boilers can use, and it is above Carnot even for coal-class steam.
- It is plausible only as total useful energy in combined heat and power, where the heat delivered to a district network also counts. The legacy figure should be read that way or dropped.
- The AI guess before the run (Carnot 53-55 % at 400 degC; 68 % electrical impossible; measured about half of Carnot) matched.

## Checks
- Carnot is 0 at equal temperatures.
- The inverse steam temperature returns 68 % exactly.

## Limits
- Combined heat and power totals were not found in the search, so the 80 %+ figure stays [recall].
