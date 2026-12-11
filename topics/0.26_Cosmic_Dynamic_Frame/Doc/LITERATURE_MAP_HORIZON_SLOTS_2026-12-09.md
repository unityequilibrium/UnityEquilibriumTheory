# Field map: why the cosmic count uses the horizon's slots (A / L_P²)

Date: 2026-12-09. Topic 0.26, Λ line. Owner's question: "ทำไมช่องละ ½kT" → "Read field first".
Sources are marked [full text], [abstract] or [recall]. The interpretations are AI readings and are labelled as such.

## 1. What the field says about ½kT per slot

| Source | What it shows | Read |
|---|---|---|
| Padmanabhan 2004 (gr-qc/0308070), 2009 (0912.3165) | For static horizons S = E/2T, with E the **Komar** (active gravitational) energy. Read as equipartition E = ½ n T with n = A/L_P² | [abstract] |
| Padmanabhan 2010 (1003.5665) | From the field equations, the bulk Komar energy equals ½∫dn T over the boundary, so dn = dA/L_P² in Einstein gravity. In Lanczos–Lovelock gravity dn follows the Wald entropy. The ½ can be rescaled (f/2 with dn/f); "our results do not depend on this choice" | [full text] |
| Banerjee, Majhi, Modak, Samanta 2010 (1007.5204) | Komar charge of the horizon Killing vector = 2ST in any dimension (Myers–Perry) | [abstract] |
| Basari, Krishna, Mathew 2022 (2209.00304) | In (n+1)-dimensional Einstein gravity, E_eq = 2TS and N_sur = 4S = A/ℓ_p^(n−1). In Gauss–Bonnet and Lovelock gravity, N_sur ≠ 4S | [full text] |
| Padmanabhan 2012 (1206.4916); Chakraborty & Padmanabhan 2014 (1408.4679) | dV/dt = N_sur − N_bulk. De Sitter (and every static spacetime) keeps N_sur = N_bulk ("holographic equipartition") | [abstract] |

**Correction to HK1 (wave HK2, 30 physics tests).**
- HK1 used the ADM mass and got ½ only in D = 4.
- With the Komar energy the field uses, K = 2TS holds in every dimension, so it is ½kT per slot of area L_P^(D−2) in any D. Classical equipartition would also give ½ in every D.
- HK1's reading "geometry, not equipartition" is withdrawn.
- What stands:
  - The energy shared out is the Komar energy.
  - K = 2TS is a Noether-charge identity: Komar energy is twice the heat content TS.
  - The slot count 4S follows from it.
  - HK1's exclusions also stand: horizon-frequency oscillators and phase-space states.
- Whether the slots are real microscopic degrees of freedom is Padmanabhan's interpretation. The calculation does not decide it. Padmanabhan himself says the ½ can be traded against the slot size (1003.5665).
- So the data-side statement is μη = ½ (HE1). The split into "1 slot × ½kT" is a convention, unless something outside gravity fixes the slot size.

## 2. What the field says about why the cosmic count is 4π

| Source | Argument for I_c = 4π | Read |
|---|---|---|
| Padmanabhan 2012 (1210.4174) | Planck-scale Hubble sphere has area 4πL_P², so "of the order of" 4πL_P²/L_P² = 4π modes cross it. Matter species g_eff are absorbed: "equipartition of gravitational and matter degrees of freedom" sets g_eff·N = 4π. The author calls it "probably the weakest part of the paper" | [full text] |
| Padmanabhan & Padmanabhan 2013/2014 (1302.3226, 1404.2284) | Same postulate; N ≈ 4π gives the observed Λ | [abstract] |
| Padmanabhan & Padmanabhan 2017 (1703.06144) | Spacetime becomes effectively 2-dimensional near the Planck scale (dimensional reduction, cited as model-independent), so the unit of information of a Planck 2-sphere is I_QG = 4πL_P²/L_P² = 4π. With E_QG = E_Pl/ν, the same ν ≈ 10⁴ fits both Λ and the perturbation amplitude A; then I_c = 4π[1 + O(10⁻³)] | [full text] |
| Padmanabhan 2016/2017 (1603.08658, 1702.06136) | Zero-point length gives each event an internal degree of freedom. Λ is an integration constant and is tied to the finite cosmic information | [abstract] |

**AI reading: the link the field gives.**
- The count of modes crossing the Planck-era Hubble sphere is set equal to that sphere's surface slots A/L_P² = 4π. This is N_bulk = N_sur (holographic equipartition) applied at the Planck de Sitter phase, the one state where the field says it holds exactly.
- So in the field, "the cosmic count uses the horizon's slots" is the postulate that the matter modes born at the transition equal the surface slots, because de Sitter is in holographic equipartition.
- Two supports are offered:
  - holographic equipartition of de Sitter (1206.4916);
  - dimensional reduction to D = 2 at the Planck scale (1703.06144).
- Neither is a derivation. The author of the field calls it the weakest step.

**Note for UET.**
- The 2017 version (1703.06144) is a different model from what T048 tested:
  - no inflaton;
  - a pre-geometric phase at E_QG = E_Pl/ν;
  - perturbations from horizon thermal fluctuations, amplitude ≈ 1/ν.
- T048 used the 2012 picture: inflation with N* fixed by the count.
- Both use I_c = 4π, but they predict different things.
- The 2017 version ties Λ to the perturbation amplitude A_s (one parameter ν fits both). That is a second, independent number the seed would have to match. It has not been checked in this repository.

## 3. What is still open (in the field and here)

1. No derivation of N_bulk = N_sur at the Planck transition. It is a postulate in every source read.
2. The slot size (L_P² vs other) and the ½ are tied: only μη = ½ is fixed by gravity (HE1, HK2). The data window (SR1, RH1, T048) constrains μ, so in effect it constrains the energy per slot.
3. Dimensional reduction near the Planck scale is cited as model-independent, but the sources were not read here ([recall]: Carlip 2009 and later on spectral dimension). Not checked.
4. No critique of CosMIn's 4π step was found in the search. Absence in one search is not evidence that none exists.

## 4. Possible next steps (AI proposals, owner decides)

- A. Check the 2017 version: does I_c = 4π with one ν give both Λ and A_s from published data (Planck A_s, ρ_Λ, ρ_eq)? This is a calculation from published numbers, not a new Test Card. It would show whether the 2017 picture differs from what T048 tested.
- B. Read the dimensional-reduction sources (spectral dimension 2 near the Planck scale) to see what they say about counting a Planck sphere's area. This is the only route the field offers that is not a postulate.
- C. Stop the Λ line here. The open step is the same one the field calls its weakest; nothing in UET adds to it yet.

## ค้นเพิ่ม 2026-12-11 (โหมดทำงานเอง): n_s ของเมล็ด 4π เทียบข้อมูลใหม่ (SPT-3G, CMB-SPA, DESI DR2)

อ่านบทคัดย่อ:
- **McDonough & Ferreira 2025** (arXiv:2512.05108): n_s เลื่อนขึ้นทุกครั้งที่รวม DESI DR2 BAO เข้าไป ผูกกับ τ (optical depth) และความตึงระหว่าง CMB กับ BAO
  - CMB-SPA (Planck + ACT + SPT) รวมกับ DESI ค้านโมเดลกลุ่ม attractor (Starobinsky, Higgs, α-attractor แบบ exponential) เกิน 2σ
- **Ellis, Garcia, Olive & Verner 2025** (2510.18656): Starobinsky ได้ n_s = 0.958 ถึง 0.963 อยู่ใน 95% ของ Planck–ACT–SPT (CMB อย่างเดียว) แต่ต่ำกว่า 95% ของ Planck–ACT–DESI
- **German & Hidalgo 2025** (2508.01017): ACT DR6 เดี่ยวเข้ากับ Planck การเลื่อนไป n_s ≈ 0.975 มาจากการรวมกับ DESI เท่านั้น
- **Chudaykin, Ivanov, Kallosh, Linde, Philcox & Yamada 2026** (2607.28445): ความตึงมีเฉพาะใต้ ΛCDM ถ้ายอมให้ w₀w_a เปลี่ยนตามเวลา หรือมีความโค้งลบเล็กน้อย n_s จะลดลงมาใกล้กลุ่ม attractor

**ผลต่อ UET (AI อ่าน):**
- เมล็ด 4π กับ μ = 1 ให้ n_s = 0.9627 ถึง 0.9635 (C_SEED_SPECTRAL_INDEX) ซึ่งเป็นค่าเดียวกับกลุ่ม attractor ของวงการ
- ผลจึงตามวงการทุกข้อ: ผ่านเมื่อใช้ CMB อย่างเดียว (T048 กับ ACT P-ACT) และตึงเกิน 2σ เมื่อรวมกับ DESI
- **ทางออกที่วงการใช้ ผู้เขียนปิดไว้แล้ว:**
  - ผู้เขียนเลือกให้ Λ เป็นค่าคงที่จากกฎ ไม่ใช่สนามที่เปลี่ยนตามเวลา (vacuum differences + unimodular, 2026-12-09) พื้นหลังของ UET จึงเป็น ΛCDM ทางออก w₀w_a จึงใช้ไม่ได้
  - ψ ที่เป็นพลังงานมืดก็ FAILED ไปแล้วใน T052
  - ทางความโค้งลบไม่มีที่มาในแกนของ UET การเติมเข้าไปจะเป็นการกู้ผล (§16.4)
- **ตัดสิน:**
  - ไม่ร่างการ์ด เพราะวงการตอบไว้แล้ว (B1) และผลรู้อยู่แล้วจากบทคัดย่อ
  - บันทึกว่าเมล็ดของ UET รับความตึงระหว่าง CMB กับ DESI ไปเต็มๆ
  - สิ่งที่จะตัดสินคือ CMB กับ BAO ฝั่งไหนถูก ซึ่งเป็นคำถามของวงการ ข้อมูล DESI รอบถัดไปกับ τ จาก LiteBIRD [ความจำ] จะชี้ขาด
- **ความเสี่ยงที่ต้องบอกตรงๆ:** ถ้า n_s ≈ 0.975 ยืนได้ μ = 1 จะตก แต่ไม่ได้ตกคนเดียว Starobinsky และ Higgs inflation ก็ตกด้วย
