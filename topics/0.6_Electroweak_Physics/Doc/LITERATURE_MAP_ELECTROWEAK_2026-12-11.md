# Field map: electroweak masses, and the open route-B question (does the Higgs vev carry ψ?)

> Topic 0.6 · Claude, 2026-12-11 (autonomous mode) · STANDARD §16.1 · no claim, no card
> Sources found with WebSearch and read as excerpts only; numbers quoted through them.

## 1. What the field has
- **W mass:**

| Source | m_W (MeV) |
|---|---|
| CMS 2024 | 80 360.2 ± 9.9 |
| ATLAS 2024 (arXiv 2403.15085) | 80 366.5 ± 15.9 |
| LHCb | 80 354 ± 32 |
| LEP | 80 376 ± 33 |
| CDF 2022 | 80 433.5 ± 9.4 |
| SM prediction | 80 357 ± 6 |

  - CDF disagrees with everything else. The experimental average leaves it out (CERN and Fermilab news, 2024).
  - **The measured W mass agrees with the SM. The question this topic asked ("can UET give the Weinberg angle and m_W?") has no data tension to explain.**
- **Weinberg angle, m_W, m_H, G_F:** the SM takes these as input parameters and does not derive them.
  - Author decision GS1 (topic 0.21): the gauge sector is "as given" in UET.
  - So the topic's original question ("derive θ_W") is answered **no** by an author decision, not by a calculation.
- **A varying Higgs vev is an existing field class:**
  - BBN bounds:
    - Yoo & Scherrer 2003 (astro-ph/0211545): about −0.7% to +2%.
    - arXiv 2403.09325: δv/v ∈ [−0.014, 0.026] from He-4 (2σ, PDG), but [−0.005, −0.001] from deuterium.
    - Feng et al. 2026 (2609.18168): a 1.58% uplift could reconcile He, D and Li if η differs from the CMB value.
  - The bounds depend strongly on which He-4 value is used (EMPRESS or PDG).

## 2. Where UET touches this (AI reading in words; no calculation)
- **What the amended Theory Card says:** route B gives **fermion** masses m_f s(ψ). It is silent on the W, Z and Higgs masses, which come from the Higgs vev v.
- **Two consistent readings, with different physics:**

| Reading | Fermion masses | m_W, m_Z, m_H | G_F ∝ 1/v² | What it is in field terms |
|---|---|---|---|---|
| (a) v carries ψ (Yukawas do not) | ∝ s | ∝ s | ∝ s⁻² | the "varying Higgs vev" class (Dixit & Sher; Yoo & Scherrer) |
| (b) Yukawas carry ψ, v does not | ∝ s | fixed | fixed | fermion-only scaling, with the weak scale fixed |

- **Why the choice matters (signs, AI):**
  - Weak decay rates go as G_F² Q⁵, where the energy release Q scales with the fermion masses.
    - Under (a): rate ∝ s⁻⁴ · s⁵ = s.
    - Under (b): rate ∝ s⁵.
  - Neutron–proton freeze-out at BBN, and with it the helium abundance, responds differently to the same ψ in the two readings. So BBN bounds a different combination in each.
- **What the author has already said, pointing toward (a) (AI reading, not decided):**
  - "Masses scale together" (2026-12-09).
  - "M_R carries ψ" (2026-12-11).
  - Both say every mass scale moves with ψ. If v did not, the W and Z masses would be the one exception.
- **Under (a):**
  - Route B is the varying-vev model with the strong scale held fixed. Its BBN limit (about 1–2% on s at BBN) applies directly.
  - The ψ history up to BBN is not known after T052. So it is a constraint, not a test.
- **Not UET-distinct either way.**

## 3. Open question for the author
Does the Higgs vev v (and therefore the W, Z and Higgs masses) carry ψ, like the fermion and M_R masses?
- This is a structural choice, not a parameter value.
- It decides which BBN combination bounds ψ.

## 4. Author decision (2026-12-11)
- **Author in chat:** "Yes, carries ψ". Reading (a) holds: the Higgs vev carries ψ, so every mass scale moves together. This now includes m_W, m_Z and m_H, alongside the fermion masses and M_R.
- **Consequences (AI):**
  - Route B is the field's varying-Higgs-vev class, with the strong coupling held fixed at a high scale.
  - The scalings are G_F ∝ s⁻² and weak decay rates ∝ s.
  - The field's BBN bounds on Δv/v apply directly to s at BBN: about −1% to +2% from He-4, and [−0.5%, −0.1%] from deuterium (2403.09325). These bounds depend on which He-4 value is used.
  - ψ's history up to BBN is not fixed after T052, so this is a bound, not a test.
- **Theory Card:** §1b of core/theory_card.json still names only the fermion masses. A wording amendment ("the Higgs vev carries s(ψ); fermion masses follow from fixed Yukawas, and M_R carries s(ψ) as well") was made on 2026-12-11 after the author said "Amend card" (UET-PARENT-MATTER-B expression, the m_f meaning, and the card note).
