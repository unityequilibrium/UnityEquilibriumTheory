# ZR1 burned share at the PIC electron share (2026-12-05)

Question (author chose "Compute burned share" after the perpendicular-shock map): with the electron share at the
shock read from perpendicular PIC (q = 0.09-0.17, band 0.05-0.29; `LITERATURE_MAP_PERPENDICULAR_SHOCK_HEATING_2026-12-05.md`),
how much of the hole's shocked wind is burned (radiated) and how much is kept?

Method: no new code. `burned_share` and `radius_for_share` from `core/03_lanes/persistence/uet_hole_wind_resonance.py`
(ZR1, commit 15da0c65e), same set-up as its `report()`: sigma = 200 km/s, wind state at r_h from WH1, flow time r/sigma.
burned = q + (1 - q) x (proton heat lost by Coulomb + Compton within the flow time). q = 0 and q = 0.5 repeat ZR1's two ends.

| q | burned at r_h (33.6 pc) | burned at 1 kpc | 90%-burned radius (pc) | 50%-burned radius (pc) |
|---|---|---|---|---|
| 0 (Coulomb only, ZR1) | 0.718 | 0.018 | 21.7 | 54.6 |
| 0.05 | 0.740 | 0.067 | 22.4 | 59.4 |
| **0.09** | **0.757** | **0.107** | **23.1** | **64.0** |
| 0.13 | 0.774 | 0.146 | 23.7 | 69.5 |
| **0.17** | **0.791** | **0.186** | **24.5** | **76.3** |
| 0.29 | 0.838 | 0.304 | 27.2 | 110.7 |
| 0.5 (equal, ZR1) | 0.909 | 0.511 | 35.1 | - |

Reading:
- With the PIC share the bracket narrows: at r_h 0.76-0.79 (was 0.72-0.91), at 1 kpc 0.11-0.19 (was 0.02-0.51),
  90% radius 23-24.5 pc (was 22-35), 50% radius 64-76 pc. Even the wide band 0.05-0.29 stays near the Coulomb end.
- Far out the protons keep almost all their heat, so the burned share is close to q itself.
- So inside ~25 pc the shocked wind is mostly burned; beyond ~100 pc most is kept (as proton heat), unless a
  downstream proton-to-electron channel faster than Coulomb exists. That rate is still unmeasured (coupling map).

Limits (unchanged from ZR1): q is the immediate post-shock value from PIC at beta ~1, mass ratio up to 400; the hole's
downstream beta ~14 is an AI estimate; the wind model, sigma and r_h set-up are ZR1's (AI choices). Not UET-distinct:
this is the field's two-temperature shock physics; agreement with King or Faucher-Giguere & Quataert would not favour UET.

Big picture: this fixes which half of the "burned or kept" question applies where, which the M-sigma confrontation
needs (King's momentum-driven picture assumes burned near r_h; the energy-driven picture assumes kept). Gain over
existing methods: none yet; one shared set of equations from shock to kpc, measured in later waves.
