# Can muon-catalysed d-t fusion pay for its muons? (2026-12-14)

Follows `Doc/NOTE_LATTICE_BARRIER_P_B11_2026-12-13.md`: electron screening in a solid is at most about 0.8 keV,
far from the 9 keV p-B11 needs. The field's one working route to fusion without heat is to replace the electron
by a muon. AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- A muon is a heavy electron (207 times the mass). Bound in a d-t molecule it pulls the nuclei about 200 times
  closer, so they tunnel and fuse in about a picosecond, at liquid-hydrogen temperatures.
- After each fusion the muon is usually free to catalyse again. It is lost in two ways: it sticks to the new
  alpha particle (a small chance each time), or it decays (it lives only 2.2 us).
- Making a muon costs a proton accelerator and a pion target: several GeV per muon. Each d-t fusion gives
  17.6 MeV. So the question is a count: does one muon catalyse enough fusions before it is lost?
- Guess before computing: the best measured count (about 150) gives a few GeV per muon, below the cost.

## Numbers (script `Code/03_Research/muon_catalysis_balance.py`)

Fusions per muon X = 1 / (w_s + 1/(lambda_c tau)):

| Sticking w_s | cycle 1e8 /s | 3e8 /s | 1e9 /s |
| --- | --- | --- | --- |
| 0.9 % | 74 | 95 | 106 |
| 0.5 % | 105 | 153 | 183 |
| 0.3 % | 132 | 221 | 289 |
| 0 (no sticking) | 220 | 659 | 2197 |

Cost 6 GeV of electricity per muon (Wikipedia's quoted "best recent estimates"; an Oxford thesis excerpt gives
4.7-6 GeV of beam per muon). Breakeven: X = 341 for heat equal to the electricity used, X = 852 for electricity
out equal to electricity in (40 % heat-to-electric, AI choice). At the measured X = 150 the muon yields 2.6 GeV
of heat, an electric gain of 0.18.

Sources read as search excerpts, 2026-12-14, no download: Wikipedia "Muon-catalyzed fusion" (sticking 0.3-0.5 %,
150 fusions per muon by Jones at LAMPF, about 6 GeV per muon); Oxford thesis on efficient muon production
(sticking about 0.47 %, Q = 1.87 when extra blanket heat of 26 MeV per fusion is counted); Missouri S&T thesis
(150-200 fusions per muon, 284 needed at 5 GeV per muon).

## What this means

- Even with no sticking at all, the muon's 2.2 us life caps X unless cycles run near 1e9 per second; with the
  measured sticking the count stays at 100-300, below the 341 needed for thermal breakeven and far below the 852
  for electrical breakeven. Muon-catalysed fusion is real cold fusion but not yet an energy source.
- For the author's p-B11 goal it does not help directly: a muon brought to boron binds to it and stays (the
  charge-5 nucleus holds it far more tightly than a proton does), so catalysis does not cycle [AI observation;
  standard muon-transfer physics, not checked against a source here].
- What would change the count: lower sticking (stripping the muon from the alpha), faster cycles (hot dense
  d-t), or cheaper muons. These are the field's open questions.
- Not UET-distinct: standard muon-catalysed fusion kinetics.
