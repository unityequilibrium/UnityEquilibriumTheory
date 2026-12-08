# Question brief: residual star formation s under hole feedback (SF1, 2026-12-08)

Status: brief only. **No card drafted (B1 and B3 stop it).** No data opened or downloaded. Author: "ร่างการ์ดทดสอบ s"
(chat, 2026-12-08) after wave SL1. Sources: [abstract] = abstract or search excerpt read 2026-12-08; [recall] = from
memory, must be reread before any card.

## A. Question and mapping

- **A1.** Question: is the share s of the classical cooling rate that still forms stars in cool-core central galaxies
  what wave SL1 used? Claim behind it: `C_HOLE_BUYS_TIME_NOT_ENERGY` (L1). In SL1 s is an input (`Params.s_star`,
  default 0.03, scanned 1-10 %), set from the field's numbers. SL1's outputs (fuel half-life 1.8-25 times longer,
  hole spend e_th (1-s)/s, end energy 0.39-0.94) depend on s; s itself is not computed anywhere in UET.
- **A2.** Field map: `Doc/LITERATURE_MAP_BH_JETS_2026-12-07.md` (rows "cooling-flow problem", "heating balances
  cooling", "why it self-regulates"). Measured s: O'Dea et al. 2008 (Spitzer star formation of central galaxies
  against X-ray cooling rates [recall]); McDonald et al. 2018, ApJ 858, 45: 107 galaxies, groups and clusters;
  relaxed cool-core central galaxies form stars at about 1 % of the cooling rate [abstract].
- **A3.** Mapping: AI_FROM_FIELD (s = SFR / Mdot_cool, the field's own ratio). No UET term sets it.

## B. Should there be a card?

- **B1. Has the field answered it? Yes.** s is a measured quantity (McDonald et al. 2018: ~1 %, scatter over orders
  of magnitude [abstract]). SL1 took its range from these numbers. The only honest record is "SL1 uses the field's
  measured s"; under the skill rule no card is drafted.
- **B2. Rival.** The field's number is the data itself; there is no separate model value to beat.
- **B3. Discrimination forecast.** UET minus field = 0 by construction (the input was chosen from the field).
  Below 2 sigma, so not even a "difference" card; a CONSTRAINT card would only check that the scan range 1-10 %
  covers the measured median, which is circular (the range was read from the same papers).
- **B4. Data shape (digits not opened).** McDonald 2018: 107 systems, SFR and cooling rate per system (table, as I
  recall; to be confirmed). O'Dea 2008: a few tens of central galaxies, table [recall].
- **B5. Independence.** Fails: the same numbers set SL1's input and would judge it.
- **C. Meaning.** PASS would say only that the input was copied correctly; FAIL would say the input was copied badly
  (question design, not theory). Neither outcome tells us anything about UET.

## What would make a real card (proposal, needs author choice)

The loop waves (HL1, LD1, CV1) pin the condensing share at the hole's take f = 2.6e-3 (CF1, Rafferty et al. 2006
data), so all condensed gas goes to the hole and none to stars. With stars, the condensing share must be s + f,
and the loop then fixes where the floor t_cool/t_ff sits for a given s. A wave "SF1: does the loop with stars
still pin the floor near 10, and what s does a floor of 10-30 allow?" would give UET a number (an allowed range
of s, or of SFR/hole-take) that is not an input. Only then is a CONSTRAINT card against McDonald 2018 meaningful,
and it would use the floor data (Rafferty 2008, ACCEPT) or the hole take (Rafferty 2006) as calibration, never the
SFR table. Not UET-distinct: the field's precipitation picture makes the same link, so the gain is a common
ledger, not a new prediction.
