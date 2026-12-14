# How many p-B11 reactions can one muon make in its lifetime? (2026-12-14)

Follows `Doc/NOTE_MUON_CATALYSIS_BALANCE_2026-12-14.md`: the muon route reaches the screening scale p-B11 needs
(25 keV), but repaying a muon takes 691 reactions (heat) or 1728 (electricity). This note counts how many it can
make, using the reactivity published for the muon scheme. AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- A muon lives 2.2 us. In that time it can only help reactions that happen; the count is boron density x
  reactivity <sigma v> x lifetime.
- The muon enhancement is a ratio over bare nuclei. A huge ratio on a tiny bare rate can still be tiny.
- Guess before computing: at low energy the ratio is enormous but the rate is negligible; at high energy
  (100 keV and above) the rate is large but the muon no longer helps.

## Numbers (script `Code/03_Research/muon_pb11_yield_per_muon.py`)

Reactivity from Table 1 of Wang, Chen, Ma and Cui, arXiv 2606.01551 (semi-classical three-body treatment, read
from the arXiv HTML page 2026-12-14, no download). Upper bound [AI choice]: the p-mu atom sits in solid-density
boron (1.28e29 m^-3) for its whole life, with no loss to transfer or sticking.

| T (keV) | Muon / bare reactivity | Reactions per muon |
| --- | --- | --- |
| 0.10 | 2.7e23 | 8e-18 |
| 1.14 | 5.6e4 | 3e-10 |
| 3.85 | 234 | 1e-5 |
| 12.99 | 1.8 | 4e-3 |
| 80.60 | 0.30 | 3.5 |
| 272.12 | 0.65 | 63 |
| 500.00 | 0.63 | 83 |

Largest count in the table: 83, against 691 needed to repay the muon as heat.

## What this means

- Where the muon helps most (below a few keV, enhancement 1e2 to 1e23), one muon makes far less than one
  reaction in its life. Where reactions are frequent (hundreds of keV), the published reactivity with the muon is
  below the bare one (ratio 0.3-0.65), as the paper itself states for the magnetic-confinement window.
- Even with every favourable assumption the muon gives at most about 83 p-B11 reactions, 8 times short of
  thermal breakeven and 21 times short of electrical. The paper does not claim energy gain; it suggests the effect
  as a possible aid to ignition with lasers or compression.
- So muons do not open a cold p-B11 power route; this closes the line opened in the correction of the muon note,
  with a published number rather than an AI guess. Not UET-distinct.
- Still not covered: muon transfer to boron and sticking to the three alphas, which would lower the count further.
