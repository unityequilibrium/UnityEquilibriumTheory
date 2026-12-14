# Topic 0.32 summary: can p-B11 fusion run without a hot plasma? (2026-12-14)

For the author. This joins the four 0.32 notes of 2026-12-13 and 2026-12-14 into one answer. AI work in
autonomous mode; nothing here is an author decision and no claim is registered. Level: none (sandbox, L0).

## The question

The README's idea is small, clean fusion of proton and boron-11 (no neutrons) without the 100-300 keV plasma the
field uses. Every route has to solve the same problem: two positive nuclei must get within a few femtometres, and
p-B11 needs an effective energy of about 9 keV per pair even under the most generous counting.

## The three cold routes, each with its loss

| Route | What helps | What loses | Best number found | Needed | Note |
| --- | --- | --- | --- | --- | --- |
| Electrons in a solid (lattice screening) | electrons cancel part of the repulsion | screening is set by electron energies | about 0.8 keV measured (Raiola 2004) | 9 keV | NOTE_LATTICE_BARRIER_P_B11_2026-12-13 |
| A muon bound to the proton | the p-mu atom is 285 fm across, screening scale 25 keV | the muon lives 2.2 us and costs about 6 GeV | at most 83 reactions per muon (arXiv 2606.01551 reactivity, all-favourable count) | 691 for heat, 1728 for electricity | NOTE_MUON_CATALYSIS_BALANCE and NOTE_MUON_PB11_YIELD, 2026-12-14 |
| A fast proton beam into cold boron | the beam brings the energy directly | electrons in the target take it about 1000 times faster than fusion returns it | gain about 1e-3 at 0.1-2 MeV | gain above 1 | NOTE_BEAM_TARGET_PB11_GAIN_2026-12-14 |

For comparison, muon-catalysed d-t (the field's working cold fusion) reaches about 150 fusions per muon against
341 needed for heat: also short, by a factor of about 2.

## What this means

- None of the cold routes reaches breakeven, and each falls short for a known reason, not for lack of detail:
  screening too weak, muon too short-lived and costly, electron drag too strong.
- The muon route came closest in one respect: it is the only one that reaches the screening scale p-B11 needs.
  The first muon note wrongly said it could not help p-B11 (an AI guess without a source); a 2026 paper corrected
  that, and its own reactivity table then showed the count per muon is too small.
- The hot-plasma route works because the electrons are hot too and stop draining the ions. That is why the field
  uses it; it is outside the README's small, room-temperature idea.

## Where UET could enter

- UET adds nothing to these numbers: each note is standard physics (Gamow tunnelling, Bethe stopping, muon
  kinetics). Not UET-distinct.
- UET would matter only if the core equation changed a nuclear or screening rate. The lattice note links this to
  route B; the route-B records are R_T051_ROUTE_B_MICROSCOPE (PASS, L2) and R_T052_ROUTE_B_MU (FAILED). Any such
  shift is bounded far below the factor of 10 to 10^97 the cold routes are missing [AI inference from the
  lattice note; no new derivation here].

## Questions for the author (not answered here)

1. Is the 0.32 goal "fusion at room temperature" or "small, clean fusion"? The second allows a small hot plasma
   or a beam-plasma device; the first is closed by these numbers.
2. Should 0.32 look at the small hot devices the field studies (laser-driven p-B11, compact beam-plasma), or stop?
