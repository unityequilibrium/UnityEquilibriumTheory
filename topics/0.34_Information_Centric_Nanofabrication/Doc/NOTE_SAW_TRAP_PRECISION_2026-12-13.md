# Can a 5 GHz surface-acoustic standing wave hold one silicon atom to 0.1 nm? (2026-12-13)

Topic 0.34 is one of the author's future ideas (0.27-0.39). `Code/01_Engine/Engine_ICN_Atomic_Tweezer.py` says
two opposing 5 GHz surface acoustic waves (SAW) on lithium niobate make standing-wave traps, and that a 0.01 degree
phase step moves a trapped atom by about 11 pm, so SAW "bypasses all optical limits". This note checks whether the
trap holds an atom at all. AI work in autonomous mode. Level: none (sandbox, L0).

## Physics in words first

- A standing wave has still points (nodes) every half wavelength. Shifting the phase of one wave slides the nodes,
  and a tiny phase step slides them by a tiny distance. That part of the engine is right.
- But where the well's centre is and how tightly an atom sits in it are different things. At room temperature an
  atom jiggles with energy kT of about 0.026 eV. It stays within 0.1 nm only if the well is steep enough that a
  0.1 nm step costs about kT.
- An atom on a vibrating surface mostly rides along with it. The most a fast oscillation can give as a steady
  trapping force is the Kapitza (ponderomotive) potential, about m omega^2 u^2 / 4 for a surface amplitude u.
- Extreme cases: a micrometre bead (acoustic tweezers in the field, [recall]) is billions of times heavier and is
  pushed by the fluid's pressure field, so it can be trapped; one atom is not.

## Numbers (script `Code/03_Research/saw_trap_precision.py`)

| Quantity | Value |
| --- | --- |
| Wavelength at 5 GHz, 3900 m/s | 780 nm (nodes every 390 nm) |
| Kapitza depth bound for Si at u = 0.1 nm (AI choice, large) | 7.2e-7 eV = 2.8e-5 of kT at 300 K |
| Thermal spread in that well | 17 um, wider than the 0.39 um node spacing |
| Depth needed for a 0.1 nm spread at 300 K | 2.0e4 eV (a Si-Si bond is about 2.3 eV [recall]) |

## What this means

- The well is too shallow by about ten orders of magnitude to hold a single atom, and to hold it to 0.1 nm the
  well would have to be about ten thousand times deeper than a chemical bond. The picometre figure in the legacy
  engine is node motion, not atom placement (`LEGACY_UNREVIEWED`).
- The field places single atoms with scanning-probe tips (atoms moved one by one, and hydrogen-resist lithography
  for phosphorus-in-silicon devices [recall]); its limit is speed, not precision. Throughput is the next question.
- The author's goal (cheaper, more local chip making than EUV fabs) stays open by the routes the field uses:
  nanoimprint, directed self-assembly, area-selective atomic layer deposition and multi-beam writing [recall].
  Not UET-distinct: classical mechanics and equipartition.
