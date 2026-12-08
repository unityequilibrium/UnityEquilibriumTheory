# Field map: how strong is the magnetic field in a black hole's shocked wind? (topic 0.2, 2026-12-04)

Why this map: wave WC2 (`C_HOLE_WIND_COUPLING`) found that turbulence can burn the shocked wind's heat only if the
plasma beta is below about 1.2, i.e. B ~ 0.015-0.075 G at 73-365 pc (sigma = 200 km/s). This map asks what the field
knows about that field. Author chose this map on 2026-12-04.
Reading marks: [ตอน] = passages read, [บทคัดย่อ] = abstract only, [ความจำ] = AI recall.

## 1. Two regions, often mixed up

An energy-driven outflow has two shocked layers (FGQ 2012; Nims, Quataert & Faucher-Giguere 2015 [ตอน]):

| Layer | Made of | Field there | Matters for |
|---|---|---|---|
| shocked wind (reverse shock) | the hole's own 0.1c wind | whatever the wind carried out from the disc, compressed | WC1/WC2: whether the heat is burned |
| shocked ambient gas (forward shock) | the galaxy's gas | the galaxy's field, compressed and maybe amplified | radio and X-ray emission we see |

Nims et al. [ตอน]: "Most of the emission is produced by the forward shock ... rather than by the reverse shock".
So most observed fields are fields of the ambient layer, not of the layer WC2 needs.

## 2. What sets the field in the shocked wind

The field in the shocked wind comes from the field the wind carries out from the disc.

**AI derivation (rough, not a wave).** It is only a ratio of standard strong-shock jumps:
- Let the wind's magnetization be sigma_w = B^2 / (4 pi rho v^2) just before the reverse shock. The field is assumed
  across the flow and weak (sigma_w << 1).
- A strong gamma = 5/3 shock compresses it 4 times and gives thermal pressure (3/4) rho v^2. The magnetic pressure
  becomes 8 sigma_w rho v^2.
- The post-shock beta is therefore beta = 3 / (32 sigma_w). The ions hold the pressure (T_e << T_i), so this is also
  beta_i.
- **Result:** turbulence burns half its power (beta_i = 1.2) when sigma_w ~ 0.08, i.e. when the wind still carries
  about 8% of its kinetic energy flux as magnetic energy.
- This is order-of-magnitude only: at sigma_w ~ 0.1 the compression is already below 4.

So the question "how strong is B?" becomes "how magnetized is the hole's wind when it hits the gas?"

| Launch picture | Source | What it implies for sigma_w |
|---|---|---|
| Radiation-driven Eddington wind (momentum L/c) | King & Pounds 2015 [ตอน, sec. 4] | no field needed to launch; the wind's magnetization is not set by the model (open) |
| Magnetically driven (MHD) disc wind | Fukumura et al. 2018, PDS 456 (arXiv 1808.08935) [ตอน] | the field launches the wind; the fitted parameters are truncation radius and density, and no field strength at large radii appears in the passages read |
| UV line driving | Hagino et al. 2015 (PDS 456 Monte Carlo) [บทคัดย่อ seen in search] | a major part of the acceleration from lines; field not needed |
| Blandford-Payne type winds, far from the disc | not found in this search | how much Poynting flux is left at pc scales was not found; asked as open question 1 |

## 3. Field amplification at the shock

| Source | Kind | Finding |
|---|---|---|
| Caprioli & Spitkovsky 2014b (arXiv 1401.7679) [บทคัดย่อ] | hybrid simulations, non-relativistic shocks | upstream field amplified more than 10 times at Alfven Mach number 100, growing as M^(1/2), when ion acceleration is efficient (mostly quasi-parallel shocks) |
| Nims et al. 2015 [ตอน] | assumption for the ambient layer | fiducial 3 mG from compressing a ~mG field of star-forming galaxies; "uncertain amplification" near the shock |

AI reading [rough]: the Alfven Mach number is M_A = sigma_w^(-1/2). Amplification by ~sqrt(M_A) gives post-shock
magnetic energy of order a few percent of the flow energy at M_A ~ 100. That is beta of tens, not ~1. The scaling is
from the abstract only and is not checked against the paper's figures.

## 4. What is observed

| Data | Status | Source |
|---|---|---|
| Radio from radio-quiet quasars correlates with [OIII] outflow width; read as shock-accelerated particles in quasar winds; implied L_wind ~ 4% L_bol | 568 obscured quasars | Zakamska & Greene 2014 [บทคัดย่อ] |
| Same idea, newer sample | not read | Liao et al. 2024 (arXiv 2401.05212) |
| Field in the shocked wind itself | no measurement found | — |

## 5. What is open

1. The magnetization of a 0.1c black-hole wind at 10-1000 pc. It decides beta_i of the shocked wind and so whether
   turbulence can burn its heat. No source here gives it.
2. Whether UFOs are mainly radiation-, line- or magnetically driven: this sets whether sigma_w is small or order unity
   at launch.
3. Whether the reverse shock of the wind is quasi-parallel (efficient amplification) or quasi-perpendicular.

## 6. Link to the big picture

- MS1: sigma^4 needs a burned (cooled) shell.
- WC1/WC2: how far out the wind is burned depends on proton-electron coupling.
- WC2: turbulence helps only if beta_i < 1.2.
- This map: beta_i < 1.2 needs a wind that still carries ~8% of its energy as magnetic energy at the reverse shock (AI
  rough derivation). Radiation-driven pictures and shock amplification (rough reading) point to beta of tens, so the
  turbulence route probably does not burn much, unless the wind is magnetically launched and stays magnetized.
- The author's "energy flowing through" image maps here to how the wind's energy is split between motion, heat and
  field when it hits the galaxy (AI mapping).

Gain over existing methods: none yet; reading plus one rough jump-condition estimate. The estimate turns WC2's
"B ~ 0.01-0.08 G" into one dimensionless condition (sigma_w ~ 0.08) that a wind model can be checked against.
No code, data or card.
