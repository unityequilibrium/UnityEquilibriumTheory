# SS1: the threshold when the burned share follows the shell's own speed (2026-12-06)

Question (author chose "Test shell speed", then "คำนวณเลย"): TH1 and LK1 burned the shocked wind with a flow time
fixed at R/sigma. FGQ 2012 eq. (17) puts the burned zone at R ~ L/v_s^1.4 (`FGQ_GAP_CHECK_2026-12-06.md`). What do the
thresholds become when the burned share uses the shell's own speed?

Code: `core/03_lanes/persistence/uet_hole_shell_speed.py` (commit f5c5e9f60), 89 physics tests in
`core/05_tests/physics/test_hole_shell_speed.py`, claim `C_HOLE_SHELL_SPEED_THRESHOLD`, result `R_SS1_HOLE_SHELL_SPEED`.
Speed fed in (AI choice): v_s = max(|Rdot|, R/t), t = time since the hole switched on; while resting at R0, v_s = R0/t.
Shocked-wind density taken at v_s (FGQ eq. 14). sigma mode (v_s = sigma) runs the same code and reproduces TH1/LK1.

Threshold M/M_sigma (sigma = 200 km/s, q = 0.17 unless noted, start 1 pc, reach 1 kpc within t_S):

| case | flow time R/sigma (TH1/LK1) | own speed (SS1) |
|---|---|---|
| no leak, q = 0 | 0.0023 | 0.0047 |
| no leak | 0.0028 | 0.0104 |
| open 100% | 1.84 | 1.22 |
| open 50% | 1.21 | 1.08 |
| open 20% | 1.00 | 1.00 |
| open 5% | 1.00 | 1.00 |
| open 2% | 0.99 | 0.99 |
| open 100% / 20% / 2%, start 10 pc | 1.86 / 1.01 / 0.081 | 1.22 / 0.98 / 0.098 |

Reading:
- Without leakage the slow shell of a light hole burns more, so the threshold rises 2-4x, still ~100x below M_sigma.
  The smooth-bulge problem (King 2010 eq. 30, FGQ) is unchanged.
- With leakage the band narrows: 0.98-1.22 M_sigma for 20% or more open (was 0.8-1.9). Near M_sigma the push is
  mostly momentum and the shell moves below sigma (King's d(R Rdot)/dt = 2 sigma^2 (m - 1)), so it burns more than
  R/sigma assumed and King's gate gets stronger, not weaker.
- My hand estimate before the run (the shell runs at ~900 km/s and the threshold falls) was wrong for the leaky case:
  900 km/s is the coasting speed of a fully kept, non-leaking wind, which a leaking bubble near M_sigma never reaches.
- Small open fractions are still start-dependent (0.99 at 1 pc, 0.098 at 10 pc).

Limits: thin spherical shell, smooth isothermal bulge; v_s choice, age cap and steady density are AI choices;
b tabulated per mass on a 36 x 15 grid in (log R, log v_s). Not UET-distinct.

Big picture: TH1 -> LK1 -> SS1 make the chain's M-sigma result rest on the field's physics at each step. The leaky-bubble
answer (~M_sigma) is now insensitive to the flow-time choice; it still depends on an open fraction that UET does not fix.
Gain over existing methods: none yet.
