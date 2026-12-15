# Atom-by-atom building time with a scanning probe (2026-12-15)

Question: at the measured speed of the best automated atom-by-atom assembly, how long would one probe tip take to place the atoms of a chip-scale structure, and how many tips in parallel would one year need?

Script: `Code/03_Research/probe_placement_time.py`. Sandbox, no claim. Not UET-distinct: serial-write throughput (rate times count).

## Rate
- Kilobyte atomic memory (Kalff et al. 2016): 8000 bits on chlorine-covered Cu(100), at 77 K in vacuum, written automatically in "a few hours" (press summary).
- Reading "a few" as 2-5 h (AI choice) gives 0.44-1.11 placements per second per tip.

## Results
| What is placed atom by atom (AI-chosen scales) | Count | One tip | Tips for one year |
|---|---|---|---|
| one atom per transistor of a modern chip | 1e10 | 285-713 years | 285-713 |
| a silicon monolayer over 1 mm^2 [recall areal density] | 6.8e12 | 1.9-4.9e5 years | 1.9-4.9e5 |
| 1 mg of silicon | 2.1e19 | 6e11-1.5e12 years | 6e11-1.5e12 |

## Reading
- Placing one atom per transistor is within reach of a few hundred parallel tips for a year. That is the single-dopant and quantum-device use the field already pursues.
- Building bulk material atom by atom is not. One milligram takes one tip about 44-110 times the age of the universe [recall: 1.38e10 years].
- The AI guess before the run (centuries for one atom per transistor, about 1e5 years for a monolayer) matched. Its "millions of tips" was right only for the monolayer and larger.

## Checks
- The kilobyte returns 2.000000 h at the fast rate.
- 1 mg of Si is 3.56e-5 mol.
- Time is linear in count.

## Limits
- The rate is one press figure for one system, with vacancies on Cl/Cu at 77 K. It is not silicon at room temperature.
- Error correction and repositioning between sites would slow it further.
