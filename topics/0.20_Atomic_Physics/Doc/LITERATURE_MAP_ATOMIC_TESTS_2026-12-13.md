# Field map: atomic precision tests and where UET already meets them (2026-12-13)

AI-written map (STANDARD §16.1) for topic 0.20. It indexes results that already exist in core. No new calculation, no data opened.
Its question: which atomic measurements test the parent action, and which of them UET has already met.

## 1. What the field measures (sources named in the records below)
| Measurement | What it constrains | Where UET has met it |
|---|---|---|
| Ives–Stilwell Doppler on stored Li⁺ ions (Botermann et al. 2014) | time dilation, RMS α | T013, PASS, L2: ε = 1.47×10⁻⁹ at z = 0.64 |
| Michelson–Morley / Kennedy–Thorndike resonators (Herrmann 2009, Tobar 2010) | RMS P_MM, P_KT | T022, PASS, L2: the model gives 0 |
| Yb⁺ E3/E2 and E3/Cs clocks, 2010–2019 (Lange et al. 2021) | present drift of α and μ | T053, PASS, L2: one ψ drift fits both, d ln s/dt = (4.7 ± 3.9)×10⁻¹⁷ per yr |
| Torsion balances and MICROSCOPE | weak equivalence principle, fifth force | T016 (portal) and T051 (route B, β_s ≤ 8.8×10⁻⁶) |
| Oklo Sm-149 resonance (Flambaum & Wiringa 2008) | X_q = m_q/Λ_QCD over 1.8 Gyr | topic 0.16 note: \|δln s\| < 5.1×10⁻⁹ |
| Oscillating-field clock searches (arXiv 2312.13723 and others) | d_me, d_g, d_e at 10⁻²⁰–10⁻¹⁵ eV | dark-matter note addendum 15: about 10× short of route B's T051 cap |

## 2. The derived links that connect them (L1)
- `C_MU_ROUTE_B` (NP3): Δln μ = −0.696 Δln s.
- `C_ALPHA_ROUTE_B` (AR1): q_α = 0.010–0.012, which is 0.014–0.018 of μ's charge, with the opposite sign.
- X_q charge 7/9 (NP1).
- These fixed ratios are where route B differs from the field. In the field, d_e, d_me, d_g and d_mq are free. In route B, one number s moves them all.

## 3. What the field still has open, and UET's position
- **The hydrogen spectrum and QED:**
  - Not touched. The parent action holds QED unchanged in the matter sector (Theory Card 1b), so UET reproduces the field here by construction.
  - The legacy Rydberg benchmark was the standard formula (README).
- **The proton-radius puzzle, and the muonic-hydrogen Lamb shift [recall, not read]:**
  - Route B moves m_μ and m_p with s by fixed ratios, and moves nothing that depends on flavour. So it cannot make muonic and electronic hydrogen disagree.
  - Same reasoning as the topic 0.8 note on g-2, where the light-scalar loop is 10⁻⁵¹.
- **A possible new step:** a card on the cross-clock ratio, combining T053's drift with a third clock type whose α:μ sensitivity differs. It needs data the repository does not have, so it needs the author's permission before any download.

## 4. Status
- Topic 0.20 has no claim of its own. Its tests live in core (T013, T022, T053) and topic 0.16.
- The README line "no work" means no topic-local work, not no atomic tests.
- Not UET-distinct, except the fixed charge ratios in §2.
