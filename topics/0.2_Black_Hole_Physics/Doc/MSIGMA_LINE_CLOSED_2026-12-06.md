# Topic 0.2: the M-sigma line is closed (2026-12-06)

Author decision (chat, 2026-12-06): "Close M-sigma line", after wave SS1. Closed means no further waves or cards on this
line until one of the reopening conditions below holds. Nothing is removed; every claim stays at its level.

Question the line answered (author 2026-12-04): does the energy flowing through a black hole stop its growth at M ~ sigma^4?

## What the chain established (all L1_CONSISTENT, no data compared)

| step | claim | finding |
|---|---|---|
| MS1 | C_HOLE_FEEDBACK_MSIGMA | a cooled (burned) wind gives King's M_sigma = 3.1e8 M_sun at 200 km/s; an uncooled wind has no threshold |
| WC1, WC2 | C_HOLE_WIND_COOLING, C_HOLE_WIND_COUPLING | the burned zone is set by how fast heat reaches electrons: King (one temperature) ~0.9 kpc, FGQ (Coulomb) ~r_h |
| WM1, WD1, WH1 | C_HOLE_WIND_MAGNETIZATION, _DISSIPATION, _HEATED | the wind's field and where its proton heat goes |
| ZR1 (+ PIC q) | C_HOLE_WIND_RESONANCE | burned inside ~25 pc, mostly kept beyond ~100 pc (electron share q = 0.09-0.17) |
| FGQ check | (note) | ZR1's code gives FGQ's own 0.7 pc at FGQ's settings; the gap was set-up (L, shell speed) |
| TH1 | C_HOLE_THRESHOLD_PARTLY_BURNED | smooth bulge with the chain's own burned share: threshold 0.002-0.005 M_sigma, the field's known problem (King 2010 eq. 30) |
| LK1 | C_HOLE_LEAK_RESTORES_THRESHOLD | a bubble leaking through >= 20% of the sky returns 0.8-1.9 M_sigma (Zubovas & Nayakshin 2014) |
| SS1 | C_HOLE_SHELL_SPEED_THRESHOLD | burned share at the shell's own speed narrows that to 0.98-1.22 M_sigma; no-leak case stays ~100x low |

## Where it stands

- The chain reproduces the field's M-sigma physics from one set of equations, shock to kpc: King's gate (burned wind
  near the hole), FGQ's two-temperature kept wind further out, and the field's fix (energy leaking from non-spherical gas).
- The answer "about M_sigma" rests on an open fraction of the sky (>= ~20%), which is gas geometry. UET does not fix it,
  and no survey measures it for the hot bubble in the Eddington phase (`LITERATURE_MAP_OUTFLOW_OPENING_ANGLES_2026-12-05.md`).
- No UET-distinct number: the question brief (`PROPOSAL_MSIGMA_CARD_2026-12-05.md`) found UET minus King = 0, so no card.

## Reopen when any of these holds

1. The author gives a mapping from UET quantities to the open fraction (or to bicone angles), so it is not an AI_GUESS.
2. A UET-side derivation fixes the open fraction or the electron-proton coupling rate behind the shock.
3. A measurement of the hot bubble's escape fraction, or of a downstream coupling faster than Coulomb, appears.

Gain over existing methods: none measured; the gain on offer is one shared equation set instead of separate King, FGQ
and leakage models. What blocks it: mapping (open fraction) and data.
