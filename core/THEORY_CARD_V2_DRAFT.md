# UET Theory Card — `UET_PARENT` v2 (การ์ดคู่ขนาน, อนุมัติแล้ว)

> **สถานะ: APPROVED เป็นการ์ดคู่ขนาน** — ผู้เขียน (santxkoz) อนุมัติในแชต 2026-11-28 ("Approve parallel card") ร่างโดย Claude 2026-11-27 (ร่างแรก) และ 2026-11-28 (ร่างที่ 2) **v1 ([`THEORY_CARD.md`](THEORY_CARD.md)) ยังเป็นการ์ดหลักที่ใช้อยู่** ชื่อไฟล์ยังมีคำว่า DRAFT เพื่อไม่ให้ลิงก์ในโค้ดและบันทึกเดิมเสีย
> **ผู้เขียนตัดสินแล้ว 4 ข้อ (ในแชต 2026-11-28, §11):** v2 เป็นการ์ดคู่ขนานกับ v1, ใช้ unimodular gravity (ข), χ คล้าย Higgs, รับข้อกำหนดมวลทุกตัวมาจาก field ส่วนการอนุมัติการ์ดยังไม่ได้ทำ
> Machine-readable: [`theory_card_v2_draft.json`](theory_card_v2_draft.json) · Standard: [`docs/STANDARD.md`](../docs/STANDARD.md) §3
> **ที่มา:** topic 0.23 [`STRESS_12`](../topics/0.23_Unity_Scale_Link/Doc/STRESS_12_PARAMETER_SCALING_RETURNS.md), [`STRESS_13`](../topics/0.23_Unity_Scale_Link/Doc/STRESS_13_WHERE_COMBINING_FORCES_RELATIONS.md), [`STRESS_14`](../topics/0.23_Unity_Scale_Link/Doc/STRESS_14_OPEN_ITEMS_AND_CARD_V2_PHYSICS.md); wave S1, D1, C1, B1, A2 (2026-11-27) และ V2-W4, V2-EF, V2-UM (2026-11-28), V2-GB และแผนที่ Goldstone–Higgs portal (2026-11-29)
> **ระดับ:** สมการทุกบรรทัดยังเป็น `L0_SPECULATIVE` เพราะการ์ดยังไม่อนุมัติ แต่ **derivation check ผ่านแล้ว** (202 physics test) จึงพร้อมใช้ทันทีที่อนุมัติ
> เหตุผลและการเลือกทั้งหมดเป็น **ข้อเสนอของ AI** ยกเว้นที่เขียนว่าผู้เขียนตัดสิน

## 0. ทำไมต้องมี v2

- **v1 ไม่กำหนดค่าพารามิเตอร์ใดเลย** พารามิเตอร์ที่มีมิติ 5 ตัวให้อัตราส่วนกับมวล Planck 4 ค่าที่ไม่มีอะไรทำนาย (STRESS_12) ปัญหาเดียวกับที่ topic 0.23 เคยเจอเรื่อง parameter scaling
- **v1 ไม่ปิดภายใต้ renormalization** one loop สร้างพจน์ ξ_χ|χ|²R ที่การ์ดไม่มี (`C_B1_RG_FIXES_ONLY_DIMENSIONLESS`)
- บังคับ scale symmetry กับ v1 โดยไม่เพิ่มพจน์ ทำให้ portal และมวลหายหมด (`C_S1_SCALE_INVARIANT_RESTRICTION`)
- เพิ่มสองพจน์แบบ Higgs-dilaton แล้ว การแลกเปลี่ยนสสารกับ space กลับมา และอัตราส่วนมวลทุกตัวกลายเป็นอัตราส่วนของ coupling (`C_A2_HIGGS_DILATON_EXTENSION`)

**สิ่งที่ v2 แก้ได้:** การ์ดปิดภายใต้ RG (ไม่มีพจน์ที่ถูกสร้างแล้วหายไป), ไม่มีพารามิเตอร์ที่มีมิติ, ไม่มีขอบ Cassini บน coupling ของ gravity
**สิ่งที่ v2 แก้ไม่ได้:** ลำดับขั้น (hierarchy) ยังอยู่ แค่ย้ายไปอยู่ใน coupling ไร้มิติที่เล็กมาก (α ≈ 7.4e-38 ξ_φ สำหรับ lane นิวคลีออน, 1.3e-33 ξ_φ สำหรับ lane Higgs, β/ξ_φ² ≈ 2.9e-120 สำหรับพลังงานมืดในทางเลือก (ก)) ข้อนี้เป็นปัญหาเปิดของฟิสิกส์ทั้งวงการ ไม่ใช่ของ UET อย่างเดียว

## 1. สมการแกน

หน่วย natural (ħ = c = 1), signature (−,+,+,+), field เป็น canonical แล้ว (k, Z, ε ของ v1 ถูกดูดซับตาม §5 ของ v1), X ≡ |χ|² = χ₁² + χ₂²

```
S = ∫ d⁴x √−g [ ½ F(φ, X) R − ½ (∇φ)² − ½ (∇χ_A)² − V(φ, X) ]  (+ S_matter ถ้ามี)

F(φ, X) = ξ_φ φ² + ξ_χ X
V(φ, X) = (λ_χ/4) (X − (α/λ_χ) φ²)² + (β/4) φ⁴
```

ไม่มีพารามิเตอร์ที่มีมิติ action คงตัวภายใต้ g → s⁻²g, φ → sφ, χ → sχ

| formula_id | สมการ | โค้ด | ตรวจแล้ว |
|---|---|---|---|
| UET-V2-ACTION | action ข้างบน | — | — |
| UET-V2-DILATON-EOM | E_φ = □φ + ξ_φ φ R − ∂V/∂φ = 0 | `uet_card_v2.dilaton_residual` | Euler–Lagrange, 20 จุด, rel < 1e-10 |
| UET-V2-MATTER-EOM | E_A = □χ_A + ξ_χ R χ_A − 2 (∂V/∂X) χ_A = 0 | `uet_card_v2.matter_residual` | เช่นเดียวกัน |
| UET-V2-METRIC-EOM | E_μν = F G_μν − T_μν − (∇_μ∇_ν − g_μν □) F = 0 | `uet_card_v2.metric_residual` | minisuperspace Bianchi I, 20 จุด |
| UET-V2-DILATATION | φE_φ + χ_A E_A + g^μν E_μν = ½ □J, J = (1+6ξ_φ)φ² + (1+6ξ_χ)X | `uet_card_v2.dilatation_combination` | off shell, 20 จุด + negative control |

T_μν = Σ ∂_μf ∂_νf − g_μν[½(∇φ)² + ½(∇χ)² + V] และ δS/δg^μν = ½√−g E_μν
ข้อ UET-V2-DILATATION ให้กระแส j_μ = ½∂_μJ ที่ถูกอนุรักษ์ (□J = 0 on shell) เป็น Noether current ของ scale symmetry

**สสารอื่นนอกจาก χ (ข้อกำหนดใหม่ในร่างที่ 2, ผู้เขียนรับแล้ว 2026-11-28):** ถ้าการ์ดมีสสารอื่น (S_matter) มวลของมันต้องมาจาก φ หรือ χ ผ่าน coupling ไร้มิติ คือเป็นฟังก์ชันดีกรี 1 ของ (φ, χ) ข้อนี้ไม่ใช่การเลือกเพื่อความสวย มันตัดสินผล Cassini (§6.1)

**ข้อกำหนดนี้รวมมวลจาก QCD (สมมติฐานที่ระบุชัด, ผู้เขียนสั่งเมื่อ 2026-11-29: "Yes, state it"):** มวลของนิวคลีออนส่วนใหญ่มาจาก Λ_QCD ไม่ได้มาจาก Yukawa ดังนั้น Λ_QCD ต้องเป็นดีกรี 1 ด้วย (Λ_QCD ∝ φ) เงื่อนไขนี้เป็นจริงได้ก็ต่อเมื่อใช้ regularization ที่รักษา scale symmetry ระดับควอนตัม คือให้สเกล renormalization ขึ้นกับ field (Shaposhnikov & Zenhäusern 2009) แทน dimensional regularization ที่มีสเกลคงที่ ซึ่งทำให้ Λ_QCD คงที่และละเมิดข้อกำหนด
- **ทำไมต้องระบุ:** ข้อมูลพลังงานมืด (DESI DR2, Akrami et al. 2025: λ ≈ 0.70) ต้องการ ξ_φ ≈ 0.04 ถ้ามีมวลคงที่แม้ตัวเดียว Cassini จะบังคับ λ ≤ 0.0096 (`topics/0.3_Cosmology_Hubble_Tension/Doc/PROPOSAL_V2_DARK_ENERGY_SCREEN_2026-11-29.md` §C)
- **สิ่งที่ยังไม่ได้ทำ:** ยังไม่ได้ derive ว่า regularization แบบนี้ให้ dilaton ไม่ต่อกับสสารในระดับ one loop จริง (§10 ข้อ 1) และวงการยังถกกันว่ามันสอดคล้องเป็นทฤษฎีควอนตัมที่สมบูรณ์หรือไม่ (AI interpretation)

**ทางเลือกของ gravity** (ผู้เขียนเลือก **(ข) unimodular** 2026-11-28; (ก) เก็บไว้เพื่อเทียบ):
- **(ก) gravity ปกติ:** พลังงานมืดเป็นค่าคงที่ใน Einstein frame U₀ = V/F² ที่ vacuum, w = −1 ตรง ๆ
- **(ข) unimodular gravity** (√−g = 1 ใน Jordan frame, García-Bellido และคณะ 2011): เพิ่มค่าคงที่จากการอินทิเกรต Λ₀ ใน potential คือ V → V + Λ₀ ทำให้ dilaton มีศักย์ exponential และมีพลังงานมืดแบบ thawing (§6.3)

## 2. ตาราง field และ parameter

| สัญลักษณ์ | ความหมาย | mass dim | อิสระ? | เทียบ v1 |
|---|---|---|---|---|
| g_μν | metric | 0 | field | เหมือนเดิม |
| φ | dilaton = response scalar ของ UET (Φ) | 1 | field | ψ |
| χ_A (A = 1, 2) | O(2) doublet (C ในบาง lane) | 1 | field | χ̃ |
| ξ_φ | curvature coupling ของ φ | 0 | ใช่ | แทน 1/κ และ ξ_c (มวล Planck มาจาก ⟨φ⟩) |
| ξ_χ | curvature coupling ของ χ | 0 | ใช่ | **ใหม่** (v1 สร้างเองที่ one loop) |
| λ_χ | quartic ของ χ | 0 | ใช่ | λ_χ̃ |
| α | portal แบบ quartic φ²X | 0 | ใช่ | **แทน g_c** (g_c,eff = 2αφ₀ ในระดับ tree) |
| β | quartic ของ φ | 0 | ใช่ | λ_ψ |
| Λ₀ | ค่าคงที่จากการอินทิเกรต (เฉพาะ (ข)) | 4 | ไม่ใช่ coupling, เป็น initial data | Λ_eff |
| ⟨φ⟩ | สเกลเดียว (กำหนดหน่วย) | 1 | ค่าของ field | แทน κ |

**ตัดออกจาก v1:** κ (กลายเป็น M_Pl² = ξ_φ⟨φ⟩² + ξ_χ⟨X⟩), Λ, ρ\*, m_ψ², m_χ², g_c, ε
**นับรวม:** v1 อิสระ 7 ตัว (ξ_c, m_ψ², λ_ψ, g_c, m_χ², λ_χ̃, Λ_eff) → v2 ไร้มิติ 5 ตัว (ξ_φ, ξ_χ, λ_χ, α, β) + สเกลเดียว (+ Λ₀ ใน (ข))

## 3. คลาสทฤษฎีที่รู้จักแล้วที่ใกล้ที่สุด

**Higgs-dilaton** (Shaposhnikov & Zenhäusern 2009; García-Bellido, Rubio, Shaposhnikov & Zenhäusern 2011, arXiv:1107.2163; Rubio & Shaposhnikov 2014; Casas, Pauly & Rubio 2018) และ induced gravity (Zee 1979)
- map: φ ↔ dilaton, χ_A ↔ Higgs (แต่ UET ใช้ O(2) 2 ส่วน ไม่ใช่ SU(2) doublet 4 ส่วน)
- (ข) ตรงกับรุ่น unimodular ปี 2011 ที่ dilaton เป็นพลังงานมืด
- พลังงานมืดใน (ข) เป็น exponential quintessence ซึ่งวงการทดสอบกับข้อมูลไว้แล้ว (Ramadan, Sakstein & Rubin 2024; Bhattacharya et al. 2024)

## 4. สิ่งที่ต่างจากคลาสนั้น

**ยังไม่มี (none yet)** ที่ระดับ action ต่างแค่จำนวนองค์ประกอบของ χ และ **lane**:
- ใน Higgs-dilaton χ คือ Higgs และเป็น inflaton จึงได้ความสัมพันธ์ n_s–w₀ และขอบ ξ_dilaton < 0.00328 (Trashorras et al. 2016)
- ใน UET χ ไม่จำเป็นต้องเป็น inflaton ความสัมพันธ์และขอบนั้นจึง **ไม่ผูก UET** ผลคือ UET มีอิสระมากกว่าคลาสเดิม ไม่ใช่น้อยกว่า (ข้อนี้ไม่ใช่ข้อดีในการทดสอบ)
- **การไล่หาความต่าง 2026-11-29** ([`STRESS_15`](../topics/0.23_Unity_Scale_Link/Doc/STRESS_15_CARD_V2_DIFFERENCE_HUNT.md), เลขคณิตของ AI ยังไม่มี physics test): ความต่างที่วัดได้มีข้อเดียว คือ phase ของ O(2) แบบ global เป็น Goldstone ที่ไม่ถูกกิน ถ้า radial mode คือ Higgs 125 GeV และ λ_χ ≈ 0.13 Higgs จะสลายเป็น Goldstone 98.7% ขัดกับ ATLAS (BR_inv < 0.107) ต้องมี λ_χ < 2e-4 หรือ gauge O(2) ซึ่งทำให้ความต่างหายไป การเลือกเป็นของผู้เขียน
- **wave V2-GB 2026-11-29** (`03_lanes/scalar_tensor/uet_card_v2_goldstone.py`, physics test 82 ข้อ, ผู้เขียนเลือก O(2) แบบ global ที่ λ_χ เล็ก): ถ้า coupling ของ radial mode กับสสารที่มองเห็นได้มาจากมวลดีกรี 1 รูป m ∝ φ^(1−n) X^(n/2) จะได้ BR_inv = 1/(1 + R²c) โดย R → n และ c = 0.0128 **ค่านี้ไม่ขึ้นกับ λ_χ หรือ ρ₀** เพราะการลด λ_χ ทำให้ ρ₀ โต แล้ว coupling ของ Goldstone และของสสารเล็กลงด้วยตัวคูณ 1/ρ₀ เท่ากัน n = 1 ได้ 0.987 ถ้าจะผ่านขอบ 0.107 ของ ATLAS ต้องมี n ≥ 26 (ρ₀ = 26v = 6.3 TeV) **λ_χ เล็กอย่างเดียวจึงไม่พอ** และ Card ยังไม่มี gauge sector ของ electroweak จึงยังไม่มี coupling ของ r กับ W/Z
- **แผนที่งานวิจัย 2026-11-29** (`03_lanes/scalar_tensor/GOLDSTONE_HIGGS_PORTAL_MAP_2026-11-29.md`, ผู้เขียนเลือก scalar แยกที่ผสมกับ Higgs): ทางนี้คือแบบจำลองของ Weinberg 2013 ที่วงการทดสอบแล้ว (LHC, SN 1987A, ดาวนิวตรอน, N_eff) v2 ไม่ได้เพิ่มข้อจำกัดใด ความต่างข้อ H1 จึง**ต่างจาก Higgs-dilaton แต่ไม่ต่างจากวงการโดยรวม** ข้อมูล N_eff ล่าสุด (ΔN_eff < 0.107, Goldstein & Hill 2026) ตัดกรณี ΔN_eff ≈ 0.39 ของ Weinberg ออก Goldstone ต้องหลุดสมดุลก่อนการเปลี่ยนสถานะ QCD ถ้าเคยอยู่ในสมดุลความร้อน ΔN_eff ≥ 0.027

## 5. Parameter ที่ซ้ำซ้อน

- k, Z, ε, φ\* ถูกดูดซับแล้ว (เหมือน v1)
- ⟨φ⟩ กำหนดหน่วยเท่านั้น เหลืออิสระทางกายภาพ 5 ค่าไร้มิติ
- ใน (ข) ค่าเริ่มต้นของ dilaton ไม่ใช่พารามิเตอร์: shift symmetry ทำให้มันแค่เปลี่ยน A ซึ่งถูกกำหนดโดย Ω_DE วันนี้ (ตรวจแล้ว ต่างกัน < 1e-12)
- ตัวที่ data ผูกไว้ (L1 ทั้งหมด): α ≈ 7.4e-38 ξ_φ (นิวคลีออน) หรือ 1.3e-33 ξ_φ (Higgs); β/ξ_φ² ≈ 2.9e-120 ถ้าเลือก (ก)

## 6. ผลที่ derive แล้ว (ร่างที่ 2)

### 6.1 dilaton ต่อกับสสารไหม (V2-EF)

ใน Einstein frame (g_E = F g, M = 1): L_E = R_E/2 − ½K_ab ∂q^a∂q^b − U, K_ab = δ_ab/F + (3/2)F_aF_b/F², U = V/F²
- ทิศ dilaton q → e^s q เป็น Killing vector, K_ab q^b = ∂_aJ/(2F) และ U ไม่ขึ้นกับ s: dilaton ไม่มีมวล ต่อกับ field อื่นผ่านอนุพันธ์เท่านั้น
- **มวลดีกรี 1 (ข้อกำหนดใน §1):** scalar charge = 0 พอดี → γ_PPN − 1 = 0, ไม่มีแรงที่ห้าระยะไกล, ไม่มี scalarization **สำหรับ ξ_φ ทุกค่า**
- **มวลคงที่ (ละเมิดข้อกำหนด):** Brans–Dicke, α_DEF² = 2F/J → 2ξ_φ/(1+6ξ_φ), ต้อง ξ_φ ≤ 5.75e-6 (Cassini) เหมือน v1, β₀ = 0
- ระดับควอนตัม (วรรณกรรม): คงอยู่ได้ถ้าใช้ regularization ที่คงตัวต่อสเกล ไม่เช่นนั้น trace anomaly ทำให้ต่อกับสสาร

### 6.2 portal ให้แรงที่ห้าไหม (V2-EF)

- สเปกตรัมที่ vacuum (β = 0): {0, 0, m_r²}: dilaton และ phase ของ O(2) ไม่มีมวล radial mode หนัก, m_r²F → 2αφ₀²(1 + α/λ_χ) เมื่อ ξ → 0
- ระยะของ mode หนัก 0.21 fm (นิวคลีออน) หรือ 1.6e-18 m (Higgs) **ไม่มีแรงที่ห้าที่วัดได้** ขอบ g_c ของ T005, T016, T019 ไม่มีคู่ใน v2
- ราคา (AI interpretation): field ที่เบามองไม่เห็นจากสสาร field ที่มองเห็นก็หนักมาก การแลกเปลี่ยนสสาร–space ยังอยู่ในสมการ แต่ไม่มีช่องให้วัดในระยะยาว

### 6.3 พลังงานมืด (V2-UM)

- (ก): w = −1 ตรง ๆ (ΛCDM) จากเลขที่บันทึกไว้แล้วใน R_T041 ΛCDM อยู่ห่างจาก CPL Δχ² = 5.42 ซึ่งตกช่วง INCONCLUSIVE ของเกณฑ์ T041 (การอ่านเลขเดิม ไม่ใช่การทดสอบใหม่)
- (ข): U = U₀ + A e^(−λσ), **λ = 4√(ξ_φ/(1+6ξ_φ)) < 1.633**; ถ้า U₀ = 0 ทั้งเส้น w(a) ขึ้นกับ ξ_φ ตัวเดียว; wa/(1+w₀) ถูกล็อกไว้ที่ −1.51 ถึง −1.28
- ตัวอย่าง: ξ_φ = 0.016 → (w₀, wa) = (−0.965, −0.051); 0.048 → (−0.910, −0.132); 0.20 → (−0.777, −0.321)
- ช่วง λ = 0.48–0.77 ที่วงการได้ (CMB + DESI + SN) ตรงกับ ξ_φ ≈ 0.016–0.048 (แปลงเลขจากวรรณกรรม)
- **V2-SC (`C_V2_DE_SLOPE_CHARGE`, L1):** ที่ทุกจุดของ field ความชัน λ กับประจุ DEF ของมวลคงที่สัมพันธ์กันพอดี λ² = 8α²; ถ้ามวลส่วนคงที่เป็นสัดส่วน f จะได้ α = −(λ/2√2) f; Cassini จึงยอม λ ≤ 0.0096 เมื่อ f = 1 และ f ≤ 1.4% เมื่อ λ = 0.698 (ค่าที่ตีพิมพ์)

### 6.4 การเติบโตของโครงสร้าง

ส่วนที่มาจาก coupling (|μ − 1| ≤ 0.32% ใน v1, C3) เป็นศูนย์พอดีใน v2 เพราะสสารไม่ต่อกับ dilaton เหลือแค่ผลของ background w(a)

## 7. Prediction ที่วัดได้

| observable | ระบบ | (ก) | (ข) | ต่างจากคลาสที่รู้จัก? |
|---|---|---|---|---|
| γ_PPN − 1, แรงที่ห้า | ระบบสุริยะ, แล็บ | 0 | 0 | ไม่ |
| ระยะของแรงจาก portal | แล็บ | ≤ 0.21 fm | ≤ 0.21 fm | ไม่ |
| scalarization ใน pulsar | pulsar คู่ | ไม่มี | ไม่มี | ไม่ |
| w(a) | จักรวาลวิทยา | −1 | exponential thawing, 1 พารามิเตอร์ | ไม่ (เป็น exponential quintessence) |
| dG/dt | LLR | 0 | 0 ในระดับ tree (มวลและ M_Pl ขยับด้วยกัน) | ไม่ |
| m_χ²/M_Pl² | ทุกระบบ | 2α/(ξ_φ + ξ_χα/λ_χ) | เดียวกัน | ความสัมพันธ์ ไม่ใช่ค่า |

## 8. Lane mapping

| lane | สัญลักษณ์ UET | ปริมาณมาตรฐาน | สถานะ |
|---|---|---|---|
| response | Φ | φ (dilaton) | candidate; ใน v2 มองไม่เห็นจากสสารที่ระยะไกล |
| response (mode ที่ต่อกับสสาร) | Φ | radial mode หนักที่ vacuum | candidate ใหม่ ถ้าชั้น 2–3 ต้องการ field ที่ต่อกับสสาร |
| phase / charge | C | \|χ\| และ Noether charge ของ O(2) | conditional (เหมือน v1) |
| matter-space exchange | — | portal αφ²X (g_c,eff = 2αφ₀) และ ξ_χXR | candidate |
| scale current | — | j_μ = ½∂_μJ | ใหม่ (V2-W4) |

**ทางเลือกของ χ** (ผู้เขียนเลือก **คล้าย Higgs** 2026-11-28):
- **χ = นิวคลีออน** (lane ของ v1): นิวคลีออนเป็น fermion ประกอบ การใช้ scalar O(2) เป็นตัวแทนต้องเป็น effective theory; T015 (He-4 แบบ tree level) FAILED แล้ว
- **χ คล้าย Higgs** (ข้อเสนอ AI): มวล fermion มาจาก Yukawa กับ χ ซึ่งเป็นดีกรี 1 อยู่แล้ว เข้ากับข้อกำหนดของ §1 ได้ตรงกว่า แต่ทำให้ UET เข้าใกล้ Higgs-dilaton มากขึ้นอีก (มวลนิวคลีออนจาก QCD ต้องให้ Λ_QCD ∝ φ ผ่าน regularization ที่คงตัวต่อสเกล)

C ไม่ใช่มวลโดยทั่วไป และ Φ ไม่ใช่ metric

## 9. ผลต่อหลักฐานเดิม

| หลักฐาน v1 | ภายใต้ v2 |
|---|---|
| W4 (`C_PARENT_EOM_DERIVED`) | แทนด้วย V2-W4 (ผ่านแล้ว) |
| `C_EPSILON_REDUNDANT`, `C_VACUUM_SHIFT_ROUTE`, `C_UET_DEF_MAPPING` | ไม่มีความหมายใน v2 |
| T001 (L2) | ไม่ต้องใช้: ไม่มี scalarization |
| T005, T016, T019, `C_PORTAL_FIFTH_FORCE`, `C_PORTAL_COMPOSITION_EP` (L2) | ไม่มีคู่: ไม่มีแรงระยะไกลจาก portal |
| `C_B5`, `C_B6`, `C_J1` | ศูนย์หรือเล็กมาก |
| C1, C2, T040, T041 (L2) | (ก) w = −1; (ข) exponential: ต้องมี Test Card ใหม่ |
| C3 | ส่วน coupling = 0 |
| `C_EXCHANGE_DERIVED`, ชั้น 2–3 จาก action | รูปเดิม g_c → 2αφ₀ แต่ต้องตั้ง lane ใหม่ว่า δφ คือ mode ไหน |
| `C_SI1_PARENT_ACTION_SI` | ทำใหม่: หน่วย SI มาจาก ⟨φ⟩ ตัวเดียว |
| T015 (FAILED) | ยัง FAILED |
| ชั้น 2–3 ทั่วไป, ชั้นการสังเกต, Lorentz (T013, T022), O8 | ไม่เปลี่ยน |

ถ้ารับ v2 แทน v1 ควรติดป้าย "v1" ให้ claim ที่ใช้ไม่ได้ ไม่ลบ (ตาม §8 ของ standard)

## 10. สิ่งที่ยังไม่รู้ (ทำต่อได้หลังอนุมัติ)

1. ระดับควอนตัม: dilaton ยังไม่ต่อกับสสารไหมเมื่อมี one loop (ผู้เขียนกำหนดแล้วว่าใช้ regularization ที่รักษา scale symmetry ตาม §1 แต่ยังไม่ได้ derive ผล)
   - แผนที่งานวิจัย 2026-11-29 (`03_lanes/scalar_tensor/DILATON_LOOP_DECOUPLING_MAP_2026-11-29.md`): วงการตอบแล้ว ถ้า μ แปรตามสนามชุดเดียวกับที่ให้ M_P ไดลาตอนไม่ต่อกับสสารในทุกอันดับของ perturbation theory เหลือแค่ผลจาก graviton ราว 1e-33 (Brax & Davis 2014 ใช้แบบจำลองเดียวกับ v2) ถ้า μ คงที่ จะได้ α ระดับ 1 ข้อนี้เป็นผลของวงการ ไม่ใช่ derivation ของ UET; ถ้า ξ_χ ≠ 0 ผู้เขียนต้องเลือกรูปของ μ
2. การ derive ชั้น 2–3 ใหม่ด้วย mode ของ v2 (KMS, burn law) ว่า dilaton มีแรงเสียดทานในอ่างสสารผ่าน derivative coupling เท่าไร
   - **V2-L2 (2026-11-29, `C_V2_L2_DILATON_NO_FRICTION`, L1):** อ่างที่ต่อกับสสารผ่านมวลที่มาจาก field ทำให้ dilaton แบบ homogeneous มีแรงเสียดทาน**เป็นศูนย์พอดี** เพราะประจุ Q = qᵀKq̇ คงที่ไม่ว่าอ่างจะทำอะไร พลังงานแลกกันไปกลับได้ (E = Q²F/2J) ช่องที่ไม่ย้อนกลับเหลือสองช่อง คือมวลคงที่ (แรงเท่ากับ α_DEF ของ V2-SC) และ parametric resonance ของคลื่นที่ k = m_r/2
   - ผล (AI interpretation): burn law ของชั้น 2 แบบ v1 ใช้กับ dilaton ของ v2 ไม่ได้ ถ้าชั้น 2–3 ต้องมี mode ที่เผาพลังงานกับสสาร ต้องเป็น radial mode หนักหรือ Goldstone ซึ่งเป็นการเลือก lane ของผู้เขียน
   - **V2-L2R (2026-11-29, `C_V2_L2_RADIAL_BURN`, L1; ผู้เขียนเลือก radial mode, §11 ข้อ 8):** r ในอ่าง Goldstone และ fermion มี Π>/Π< = e^(E/T) (KMS) และกลับสู่ Bose–Einstein; อัตราเผา Γ₀(m/E)⟨1 + s n₁ + s n₂⟩ ตรงกับสูตรปิดของ Weldon; ตอนหยุดนิ่งได้ coth(m/4T) สำหรับ Goldstone และ tanh(m/4T) สำหรับ fermion; ที่ความถี่ต่ำ Γ ∝ ω² จึงไม่มีแรงเสียดทานที่ความถี่ศูนย์ ต่างจาก v1 ที่ได้ ohmic; อ่างร้อนดันการเผาไปทาง Goldstone มากขึ้น; ยังไม่ได้คิด Landau damping ที่ momentum แบบ spacelike
3. การเติบโตของโครงสร้างและ CMB ภายใต้ (ข) (background เท่านั้น)
4. ค่าของ coupling ทุกตัวยังไม่ถูกทำนาย (hierarchy ยังอยู่)

## 11. การตัดสินของผู้เขียน (ในแชต 2026-11-28)

| ข้อ | ทางเลือก | ผู้เขียนเลือก | ผลที่ตามมา |
|---|---|---|---|
| 1 | แทน v1 หรือคู่ขนาน | **คู่ขนาน** | v1 ยังเป็นการ์ดที่ใช้อยู่; claim ของ v1 ไม่ต้องติดป้าย; Test Card ใหม่ต้องระบุว่าใช้การ์ดไหน |
| 2 | gravity ปกติหรือ unimodular | **(ข) unimodular** | พลังงานมืดเป็น exponential thawing ที่ λ = 4√(ξ_φ/(1+6ξ_φ)) (§6.3) |
| 3 | χ เป็นนิวคลีออนหรือคล้าย Higgs | **คล้าย Higgs** | มวล fermion มาจาก Yukawa กับ χ; α ≈ 1.3e-33 ξ_φ; ระยะของ mode หนัก 1.6e-18 m |
| 4 | รับข้อกำหนดมวลทุกตัวมาจาก field | **รับ** | dilaton ไม่ต่อกับสสาร, ไม่มีขอบ Cassini บน ξ_φ (ระดับคลาสสิก) |
| 5 (2026-11-29) | ระบุว่าข้อ 4 รวมมวลจาก QCD หรือไม่ | **ระบุ** ("Yes, state it") | Λ_QCD ∝ φ ผ่าน regularization ที่รักษา scale symmetry (§1); เป็นสมมติฐานเสริมที่ผลพลังงานมืดของ v2 พึ่งพา |
| 6 (2026-11-29) | O(2) แบบ global หรือ gauge (STRESS_15 §3) | **global, λ_χ เล็ก** ("Global, small λ_χ") | wave V2-GB พบว่า BR_inv ไม่ขึ้นกับ λ_χ เมื่อ coupling กับสสารมาจาก action เดียวกัน (§4) ทางที่เหลือต้องให้ผู้เขียนเลือกใหม่ |
| 7 (2026-11-29) | ทางต่อจากข้อ 6: n ≥ 26, scalar แยกที่ผสมกับ Higgs หรือ gauge O(2) | **scalar แยกที่ผสมกับ Higgs** ("Separate scalar + mixing") | χ เป็น scalar ซ่อนที่ผสมกับ Higgs ผ่าน portal ไม่ใช่ Higgs เอง ข้อ 3 จึงเปลี่ยนความหมาย; v2 ระดับ tree กลายเป็น Higgs-dilaton + Higgs portal ของ Weinberg 2013 (`03_lanes/scalar_tensor/GOLDSTONE_HIGGS_PORTAL_MAP_2026-11-29.md`) |
| 8 (2026-11-29) | mode ของ lane ชั้น 2–3: radial mode หนักหรือ Goldstone (หลัง V2-L2) | **radial mode หนัก** ("Heavy radial mode") | r เผาพลังงานในอ่าง Goldstone และ fermion ตาม KMS ด้วยอัตรา Γ₀(m/E)⟨1 + s n₁ + s n₂⟩ (V2-L2R); ไม่มีแรงเสียดทานที่ความถี่ศูนย์; พลังงานส่วนใหญ่ไปเป็น Goldstone |

ที่เหลือ: ผู้เขียนอนุมัติการ์ดหรือไม่ (§12) หลังอนุมัติ งานแรกคือ derive ชั้น 2–3 ใหม่ด้วย mode ของ v2 และคำถามระดับควอนตัม (§10)

## 12. อนุมัติ

- **อนุมัติโดย:** santxkoz (AUTHOR) ในแชต 2026-11-28 เป็น **การ์ดคู่ขนาน** กับ v1 ตามการตัดสินใน §11
- **สิ่งที่การอนุมัติไม่ได้ทำ:** ไม่ได้เปลี่ยนระดับของสมการหรือ claim ใด (สมการยัง L0 จนกว่าจะลงทะเบียน claim ของ derivation check), ไม่ได้แทน v1, ไม่ได้ทำให้หลักฐานของ v1 ใช้กับ v2 ได้
- **ข้อจำกัดของเครื่องมือ:** `check_schema.py` ตรวจว่า Test Card อ้าง `card_id`/`version` ตรงกับ `core/theory_card.json` (v1) เท่านั้น Test Card ที่ใช้ v2 จึงยังผ่านการตรวจไม่ได้ การแก้ตัวตรวจเป็นงานเครื่องมือที่ต้องให้ผู้เขียนอนุมัติแยก
