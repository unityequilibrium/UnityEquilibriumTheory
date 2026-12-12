# Note: which α = 1 model does the seed's N* fit? (Starobinsky vs Higgs inflation)

> Topic 0.26 · Claude, 2026-12-11 (autonomous mode, "ต่อๆๆ") · not a card, criteria of T054 untouched

## Question
- T054 lumps Starobinsky (R²) and Higgs inflation together as α = 1.
- Each model has its own reheating, and so its own N*.
- Does the seed's fixed N* = 53.68–54.83 (k = 0.05/Mpc) agree with either model's own reheating?

## Field source
Source: Bezrukov & Gorbunov 2012, PLB 713, 365 (arXiv 1111.4397v2), read in full.

| Model | Own reheating | T_reh | N at k = 0.002/Mpc |
|---|---|---|---|
| R² | Scalaron decays into Higgs bosons (Gorbunov & Panin) | 3.1×10⁹ GeV (eq. 3) | 54.37 |
| Higgs inflation | Fast production of W/Z | 6×10¹³ GeV, uncertain by a factor of 2 (eq. 2) | 57.66 |

- Formula (eq. 4): N ≈ 57 − (1/3) ln(10¹³ GeV / T_r). I rechecked it: 54.31 and 57.60.

## Moving to the seed's pivot (AI arithmetic)
- Assumption: H is nearly constant during inflation, so N(0.05) = N(0.002) − ln 25 = N − 3.22.

| Model | N* at k = 0.05/Mpc | Inside the seed band 53.68–54.83? | r = 12/N² | n_s = 1 − 2/N |
|---|---|---|---|---|
| R², own reheating | 51.15 | **no**, 2.5 e-folds short | 0.00459 | 0.9609 |
| Higgs inflation, own reheating | 54.44 | **yes** | 0.00405 | 0.9633 |

- The seed's own reheating (`uet_seed_reheating`, μ = 1, w = 0) needs T_rh ≈ 1.9×10¹³ GeV. Higgs inflation's 6×10¹³ (factor of 2) is the same order of magnitude. R²'s 3×10⁹ is not.

## What this means
- The seed count is consistent with **Higgs inflation** and with how it reheats. It is **not** consistent with minimal R², whose slow scalaron decay leaves too few e-folds.
- Minimal R² stays possible only if some extra coupling speeds up its reheating. That coupling is outside UET and outside this note.
- **This is a junction, not a new number:**
  - The Λ count, through N*, prefers the one α = 1 model whose reheating matches.
  - The field itself does not choose between the two by N*.
- **T054 does not change.** The r band 0.00399–0.00416 contains Higgs inflation's 0.00405. R²'s 0.00459 lies 0.0004 above the band, far below the future σ(r) ≈ 0.001. So r cannot separate the two; their reheating history (Bezrukov & Gorbunov's points ii–iii: scalaron clumps, Higgs-mass stability) can.
- **Not UET-distinct:** Higgs inflation with its own reheating already gives N ≈ 54.4 at this pivot. UET's contribution is only that the seed count points to the same number.
- **Shared risk:** ACT DR6 (n_s = 0.9743 ± 0.0034) disfavours both α = 1 models at about 2σ for N* = 50–60 (Zharov, Sobol & Vilchinskii 2025, arXiv 2505.01129). This was already recorded on 2026-12-11.

## Limits
- The pivot shift and "r = 12/N²" are approximations. Bezrukov & Gorbunov's exact values are R² n_s 0.965, r 0.0036 and Higgs n_s 0.967, r 0.0032. The paper does not say which N each exact value belongs to.
- The comparison is only at the e-fold level, below about ±1 e-fold.

## Addendum (same day): markers that separate R² from Higgs inflation
Source: Bezrukov & Gorbunov 2012, the same paper, sections on the gravitational waves and on the allowed Higgs masses.

**Marker 1: Higgs mass and vacuum stability after inflation (data exist)**
- The paper's lower bounds on the Higgs mass, written with reference values m_t = 172.9 GeV and α_s = 0.1181:
  - R²: m_h > 116.5 + 2.6 (m_t − 172.9)/1.1 − 0.5 (α_s − 0.1181)/0.0007 GeV, ±3 GeV systematic.
  - Higgs inflation: m_h > 129.0 + 2.1 (m_t − 172.9)/1.1 − 0.5 (α_s − 0.1181)/0.0007 GeV, ±2 GeV systematic.
  - The paper says the Higgs-inflation bound depends on its UV completion (ξ after inflation and the potential during reheating).
- With m_t = 172.57 ± 0.29 GeV, α_s = 0.1180 and m_h = 125.2 GeV ([recall], PDG-type values, not read from a source here):
  - R² bound: 115.8 GeV. The measured Higgs mass is **allowed**.
  - Higgs-inflation bound: 128.4 ± 2 (systematic) ± 0.55 (m_t) GeV. The measured Higgs mass is **3.2 GeV below it**, about 1.5σ on the systematic.
- Reading:
  - The measured Higgs mass leans toward R², or toward a Higgs inflation whose UV completion lifts the bound. The seed's N* leans toward Higgs inflation.
  - **The two pressures point opposite ways.** Neither is decisive: 1.5σ on one side, about 1 e-fold of approximation on the other.

**Marker 2: gravitational waves from scalaron clumps (data do not exist yet)**
- Only R² has a long matter-dominated stage. During it, small-scale clumps form and emit gravitational waves when they collapse, merge and decay.
- The paper puts this signal in the reach of advanced DECIGO but gives no frequency or amplitude.
- For the seed: a detection would mean a long matter-dominated stage, which contradicts the seed's need for T_rh of about 10¹³ GeV under α = 1. This is a future falsifier of the seed together with α = 1.

**What is left**
- Models that mix Higgs and R² (Higgs-R², e.g. Nucl. Phys. B 2025, found in the search) can reheat fast and still be stable. Whether they fit the seed's N* is a field question that was not read here.
- This note does not model them.
- Not UET-distinct; no card. T054 is unchanged.

## Addendum 2 (same day): the mixed Higgs–R² model
Sources:
- Bezrukov, Gorbunov, Shepherd & Tokareva 2019, PLB 795, 657 (arXiv 1904.04737, "Some like it hot")
- Risdianto 2022–2025, arXiv 2207.04924 v5
- Both read through the web-fetch tool. Values marked [summary] came from the tool's summary, not the verbatim text.

**What the field says**
- The R² term pushes the strong-coupling scale of Higgs inflation back up to the Planck scale (1904.04737 §1, eq. 3: β ≳ ξ²/4π). This cures the unitarity problem.
- The predictions keep the α = 1 form n_s = 1 − 2/N, r = 12/N² (1904.04737 eq. 9). The seed's r band therefore applies to the whole family.
- How fast reheating happens depends on where the model sits:
  - In the Higgs-like region, preheating is instant (1904.04737 abstract); T_reh ~ 10¹⁵ GeV [summary].
  - In the region Risdianto studies (1 < ξ < 4.2), T_R ≲ 1.17×10¹⁰ ξ GeV (eq. 92), and about 10⁹ GeV for ξ > 4.2 [summary].
- **Neither paper discusses the stability of the electroweak vacuum with m_h = 125 GeV.** That question stays open.

**Turned into N* (AI arithmetic)**
- Method: Bezrukov & Gorbunov 2012 eq. 4, minus ln 25 to move to k = 0.05/Mpc.
- N* for each T_reh:

| T_reh | N* at k = 0.05/Mpc |
|---|---|
| 10⁹ GeV | 50.7 |
| 5×10¹⁰ GeV | 52.0 |
| 10¹⁵ GeV | 55.3 |

- The seed band 53.68–54.83 corresponds to **T_reh ≈ 7×10¹² to 2×10¹⁴ GeV**. This agrees with the seed code's own 1.9×10¹³ GeV (μ = 1, w = 0).

**Reading**
- The mixed family covers T_reh from about 10⁹ to 10¹⁵ GeV, so it can hold the seed's N*. The seed then picks out a region in the middle of the family:
  - faster than the R²-like branch (ξ of a few, ~10¹⁰ GeV);
  - slower than fully instant Higgs-like preheating (~10¹⁵ GeV).
- **This is a constraint on the mixed model's parameters (β, ξ), not a test.** Which (β, ξ) give 10¹³ GeV is not stated in the text read.
- **Status of the three pressures:**
  - **N\*:** The mixed family can meet it.
  - **Unitarity:** Cured by the R² term.
  - **Vacuum stability at m_h = 125 GeV:** Not answered in these papers.
  - **ACT n_s:** Unchanged. The relation n_s = 1 − 2/N still gives 0.963.
- Not UET-distinct. No card. T054 unchanged.

## Addendum 3 (same day): electroweak vacuum stability in R² and Higgs–R²
**Sources** (read with the web-fetch tool; [summary] marks parts the tool summarised rather than quoted):
- Li, Moroi, Nakayama & Yin 2022, arXiv 2206.05926
- Ema, Mukaida & van de Vis 2020, arXiv 2008.01096
- Search pointers: Ema 2017 (1701.07665), Gundhi & Steinwachs 2018 (1810.10546), Gorbunov & Tokareva 2012 (1212.4466)

**What the field states**
- **Inputs used by 2206.05926:** m_t = 172.76 ± 0.3 GeV, α_s = 0.1179(9), m_h = 125.25 ± 0.17 GeV.
  - The Higgs quartic λ turns negative at Λ_I ≈ 3.3×10¹⁰ GeV (eq. 2.24). The ~2σ input errors move this by about an order of magnitude.
  - The vacuum would be absolutely stable only for m_t ≲ 171 GeV.
  - The measured SM vacuum is therefore **metastable** in every α = 1 model. Higgs inflation is not the only one affected.
- **Pure Starobinsky (2206.05926):**
  - For ξ > 3/16, the Higgs stays at the origin during inflation (§3.1).
  - During preheating, parametric resonance grows the Higgs once ξ ≳ O(1) (§3.2).
  - The vacuum survives if **ξ ≲ 1.6–1.7** [summary], a bound stricter than without R². Minimal R² (small ξ) is therefore safe.
- **Higgs–R² (2008.01096):**
  - The natural size of the R² coefficient is α ~ ξ² (§1).
  - The scalaron can push λ positive again at high energy if ξ²/α is large enough, but not at every scale. Too large a ratio hits a Landau pole (§4.2) [summary].
  - No ξ²/α threshold, no bound on H or T_reh, and no survival analysis through reheating are given. These are "left for future work" [summary].
- **None of the sources read links a T_reh of about 10¹³ GeV, or instant preheating, to vacuum survival.**

**Comparison with the seed (AI reading)**
- The seed needs T_reh ≈ 7×10¹²–2×10¹⁴ GeV. This is far above Λ_I, so the vacuum must survive a hot early phase.
  - Whether thermal effects then help (a thermal mass) or hurt (thermal decay) is not answered in these sources. Their answer is not read here.
- **Map of the α = 1 family against the two requirements:**

| Corner | Stability | T_reh for the seed |
|---|---|---|
| R²-like (small ξ) | Stable in preheating (ξ ≲ 1.7) | Too slow (about 10⁹–10¹⁰ GeV), N* too small |
| Higgs-like (large ξ, α ~ ξ²) | Depends on a ξ²/α window that is not yet computed | Fast enough |

- **Result: the stability question does not close junction 12.** It moves the question to one open field calculation: does the Higgs-like part of Higgs–R², at T_reh ≈ 10¹³ GeV, keep the metastable vacuum?
- This is not a test: no number from the seed is compared with data here. No card; T054 unchanged.

## Addendum (2026-12-12): junction 12 narrowed: the thermal stage passes, preheating is still open

Sources: 2008.01096 §4 and 1507.06912 §IV, read as text through the research tool. No figure was read, and nothing was downloaded.

### What the papers state
- **Ema et al. 2020 (2008.01096) §4:**
  - The CMB normalisation, ξ²/λ + 4α ≈ 2×10⁹, bounds the scalaron mass from below: m_σ = M_P/(2√(3α)) ≳ 3×10¹³ GeV (eq. 4.2).
  - Below m_σ the running is the SM's, and **λ < 0 already from μ ≈ 10⁹–10¹⁰ GeV** for the central m_t. So the scalaron cannot make λ positive at every scale.
  - "There is no tree-level threshold correction that makes λ positive" (§4.1). λ_UV = λ + (ξ + 1/6)²/α, but the low-energy λ is unchanged.
  - Above m_σ the RG running can turn λ positive if ξ²/α is large enough (their demonstration: ξ = 10⁴ and ξ²/α = 1/2–3, tree matching only). If the ratio is too large, there is a Landau pole below M_P. The potential may then have a local minimum near m_σ. Its cosmology is "interesting" and not studied there.
- **Delle Rose, Marzo & Urbano 2015 (1507.06912) eq. 15:** a fit to the thermal-tunnelling bound with instantaneous reheating:
  M_t < 0.283(α_s − 0.1184)/0.0007 + c₁M_h + c₂ log₁₀T_RH + c₃/(c₄ log₁₀T_RH + c₅).
  - My evaluation reproduces their worked example exactly (173.65 GeV at 10¹⁶ GeV, M_h 125.09, α_s 0.1163).

### Numbers for the seed (AI arithmetic; M_h 125.20 and α_s 0.1180 are [recall])
| T_reh (GeV) | M_t bound (GeV) | with α_s 0.1171 |
|---|---|---|
| 7×10¹² | 175.19 | 174.83 |
| 1.9×10¹³ (seed) | 175.02 | 174.66 |
| 2×10¹⁴ | 174.69 | 174.33 |

- Measured m_t ≈ 172.57 ± 0.29 GeV [recall], so the thermal bound holds with **about 2.1–2.6 GeV to spare** across the seed band.
- Including the slower cooling of a dynamical reheating makes the bound stricter (the paper's figures 10–11, not read). The size of that shift is not quoted.

### What it does to junction 12 (AI reading)
- The seed's T_reh (about 1.9×10¹³ GeV) lies below m_σ ≳ 3×10¹³ GeV. **During the hot phase the potential is the SM one, with λ < 0 above about 10¹⁰ GeV.** So the SM thermal analysis applies, and it passes with instantaneous reheating.
- The scalaron does not rescue λ by a threshold correction. The Higgs-like corner needs the RG window of ξ²/α (order 1 at ξ = 10⁴ in the demonstration) to have λ > 0 where the Higgs inflates.
- **What is still open:** whether violent or tachyonic preheating in the Higgs-like corner (1812.10099, 2007.10369) drives the Higgs through the λ < 0 window between 10¹⁰ GeV and m_σ. No source read computes this. It is a field calculation (a lattice simulation), not something to guess.
- **Junction 12 therefore narrows from "stability uncomputed" to "preheating uncomputed".** The thermal stage passes. T054 is unchanged and stays L0 until data are judged.
- Not UET-distinct: the field's own metastability analyses.

## Addendum (2026-12-12, later): preheating searched; no metastable lattice study, the order of scales points to survival

### Search result
- No study found simulates preheating in Higgs–R² with a **running, metastable** λ. The search covered 2019 and later; read: 2007.10978, 2007.10369, 2503.16907, 2206.05926 and 2105.06939 (abstracts).
- Bezrukov & Shepherd 2020 (2007.10978) use "a value of 0.01 for λ throughout". They simulate only the R²-like side (β > 10⁹). They generalise to the Higgs-like side without simulating it, because that side needs 2PI methods. There, preheating is "cosmologically near-instantaneous", and the tachyonic stage lasts one to two e-folds.
- 2206.05926 (pure Starobinsky with ξ) is the only lattice study read that tracks vacuum decay; it is the R²-like corner.

### Order of scales (AI estimate from 2007.10978 eqs. 15–16; Higgs-like, ξ² ≫ λβ; φ_e ≈ 0.1 M_P)
- During preheating the homogeneous Higgs sits in the valley h_min² ≈ √(2/3) M_P φ/ξ. The scalaron amplitude falls as a^(−3/2), so h_min falls as a^(−3/4).

| ξ | h_min at the end of inflation (GeV) | e-folds until h_min reaches m_σ ≈ 3×10¹³ GeV | until Λ_I ≈ 3.3×10¹⁰ GeV |
|---|---|---|---|
| 10³ | 2.2×10¹⁶ | 8.8 | 17.9 |
| 4×10³ | 1.1×10¹⁶ | 7.9 | 17.0 |
| 10⁴ | 7.0×10¹⁵ | 7.3 | 16.3 |

- Preheating ends within about 1–2 e-folds (2007.10978). **The condensate is destroyed about 6 e-folds before the valley would descend to m_σ.** It never reaches the λ < 0 window between Λ_I and m_σ.
- After that the Higgs is thermal. At the seed's T_reh (about 1.9×10¹³ GeV) the thermal tunnelling bound passes, M_t < 175.0 against 172.57 GeV (previous addendum).

### What it means for junction 12 (AI reading)
- **A consistent path exists:**
  1. λ > 0 above m_σ through the RG window ξ²/α (2008.01096).
  2. Preheating is instant, while the Higgs is still at h ≫ m_σ.
  3. A thermal phase then follows, with the SM bound passing by about 2 GeV.
- **Not shown:**
  - The valley estimate assumes constant λ and the semiclassical picture. In the Higgs-like corner the field says the semiclassical picture is not valid (2PI needed).
  - Large fluctuations produced during the tachyonic stage could still reach the λ < 0 band. Their size relative to the barrier is not computed in any source read.
- **Junction 12 stays open but is no longer pressing:** no source shows a failure, and the order of scales favours survival. The deciding calculation (2PI or lattice with running λ) is beyond what can be done here without inventing inputs.
- T054 unchanged. Not UET-distinct.
