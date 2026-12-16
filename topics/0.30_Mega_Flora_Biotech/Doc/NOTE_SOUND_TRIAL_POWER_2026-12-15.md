# The experiment that would settle sound and plant growth (2026-12-15)

Question: how many plants per group would a controlled trial need to detect a sound effect of a given size, and what do frequency-scanning designs do to the chance of a false positive?

Script: `Code/03_Research/sound_trial_power.py`. Sandbox, no claim. Not UET-distinct: standard power analysis and family-wise error. CV 15-30 % is [recall]. The +57.5 % figure is LEGACY_UNREVIEWED.

## Field status (search results)
- Only narrative reviews exist, with no pooled meta-analysis.
- Frequency, sound level and exposure are often unreported, which blocks synthesis.
- Some widely cited gains come from a patent, not a controlled trial.

## Results
Plants per group for 80 % power at p < 0.05:

| Effect | CV 15 % | CV 25 % | CV 30 % |
|---|---|---|---|
| 5 % | 141 | 392 | 565 |
| 10 % | 35 | 98 | 141 |
| 20 % | 9 | 25 | 35 |
| 57.5 % | 1 | 3 | 4 |

- Trying k frequencies and reporting the best gives a false "effect" with probability 14 % (k = 3), 40 % (k = 10) or 64 % (k = 20).
- A fair 10-frequency scan for a 10 % effect needs 166 plants per arm with a Bonferroni correction, 1830 plants in all.

## Reading
- A +57.5 % effect would show up with a handful of plants per group. If it were real and general, small controlled studies would find it routinely and a synthesis would be easy. The field's state (scattered, mixed and under-reported results) instead fits a small or conditional effect, in the 5-20 % range or none.
- The decisive experiment is affordable: one preregistered frequency and level, sound and silent arms with matched speaker heat and vibration, blind measurement, and about 100 plants per arm.
- The AI guess before the run (about 100 per group; 3-4 for the legacy figure; about 40 % false positives at k = 10) matched.

## Checks
- n scales as 1/effect^2 exactly.
- z(0.975) = 1.959964.
- The family rate at k = 1 equals alpha.

## Limits
- The normal approximation understates n at very small sizes. A t-test needs about 2 more plants per group there.
- The CV is recalled, not measured for any species.
