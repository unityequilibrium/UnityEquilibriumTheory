# UET Theory Card — `UET_PARENT` v1

> **แทนที่แล้วเมื่อ 2026-12-16:** ผู้เขียนอนุมัติ [v3](THEORY_CARD_V3_DRAFT.md) ให้เป็นการ์ดที่ใช้อยู่ ("Approve v3") v3 คือ v1 ที่ถูกจำกัดด้วย g_c = 0, ξ_c < 0, ψ ไม่ใช่สนามใหม่ และ k = 0 การ์ดนี้เก็บไว้เป็นการ์ดอ้างอิงของ Test Card ที่ล็อกไว้กับ v1

> **สถานะ: APPROVED — อนุมัติโดยผู้เขียน (santxkoz) 2026-11-08** (ร่างโดย Claude ใน W3)
> Machine-readable: [`theory_card.json`](theory_card.json) · Standard: [`docs/STANDARD.md`](../STANDARD.md) §3
> **เจตนาผู้เขียน:** [`AUTHOR_PROPOSITION.md`](AUTHOR_PROPOSITION.md) — การ์ดนี้ครอบคลุมเฉพาะ**ชั้น 1** (สสารแลกเปลี่ยนกับโครงสร้างของ space) ส่วนชั้น 2 (เทอร์โมของระบบเปิด + การเขียนข้อมูล) และชั้น 3 (การคัดสรรด้วยการบริหารทรัพยากร) ยังไม่มีสมการ
> ระดับของสมการแกนทุกบรรทัด: `L1_CONSISTENT` (W4 derivation check ผ่าน 2026-11-08; ส่วนประกอบ off-diagonal ของ metric equation ยังไม่ได้ตรวจ — ดู `docs/standard/results/R_W4_PARENT_EOM.json`)

## 1. สมการแกน (conservative parent action)

ใช้หน่วย natural (ħ = c = 1) และ signature (−,+,+,+) ส่วน δ ≡ φ − φ\* และ |χ|² ≡ χ₁² + χ₂²

```
S = ∫ d⁴x √−g [ F(φ)(R − 2Λ)/(2κ)
               − ε( ½ k (∇φ)² + U(φ) )
               − ½ Z (∇χ_A)² − W(|χ|²)
               + ½ ε h δ |χ|² ]

F(φ) = 1 + ε ξ δ²
U(φ) = ρ* + ½ μ² δ² + ¼ λ_φ δ⁴
W    = ½ m² |χ|² + ¼ λ_χ |χ|⁴
```

| formula_id | สมการ | โค้ด |
|---|---|---|
| UET-PARENT-ACTION-001 | action ข้างบน | `02_equations/covariant/uet_covariant_matter.py::coupled_conservative_action_density` |
| UET-PARENT-METRIC-EOM | F(G+Λg) + ε(g□f − ∇∇f) = κ(T_χ + T_int + εT_φ), โดย f = ξδ² | `uet_covariant_response.py::uet_metric_residual` |
| UET-PARENT-SCALAR-EOM | ε[k□φ − U′ + f′(R−2Λ)/(2κ)] + ½εh\|χ\|² = 0 | `uet_covariant_matter.py::coupled_response_scalar_equation_residual` |
| UET-PARENT-MATTER-EOM | Z□χ_A − (m² + λ_χ\|χ\|² − εhδ)χ_A = 0 | `uet_covariant_matter.py::matter_eom_residual` |

W4: sympy derivation check ผ่านแล้ว (`05_tests/physics/test_parent_derivation.py`, 28 test, tolerance 1e-10) สมการทั้งสี่บรรทัดจึงเป็น L1

### 1b. ส่วนสสาร ทาง B (เพิ่ม 2026-12-10 ผู้เขียนอนุมัติในแชต)

```
S_matter = ∫ d⁴x √−g [ Σ_f ψ̄_f ( iγ^μ D_μ − m_f s(ψ) ) ψ_f ] + S_gauge(SU(3)×SU(2)×U(1) ตามที่วงการมี)
s(ψ) = √(1 − g_c ψ / m_χ²)
```

- สสารธรรมดาคือ fermion ของ Standard Model มวลทุกตัวคูณด้วยตัวประกอบ s(ψ) ตัวเดียวกับมวลของ χ (y_f = g_c m_f /(2 m_χ²) ที่อันดับหนึ่ง)
- χ_A ยังอยู่ ในฐานะสนามพลังงานต่ำของของประกอบที่เป็น boson (lane นิวคลีออน, lane อะตอมก๊าซ)
- ขนาดของอะตอมและแรงระหว่างอะตอมมาจาก QED กับหลักของ Pauli ไม่ได้มาจาก λ_χ
- formula_id `UET-PARENT-MATTER-B`, โค้ด `03_lanes/scalar_tensor/uet_fermion_matter.py` (MS1, `C_FERMION_MATTER_PORTAL` L1); gauge ตาม GS1 (`C_GAUGE_SECTOR_AS_GIVEN`)
- สมการสี่บรรทัดเดิมไม่เปลี่ยน; T015 ยังเป็น FAILED

## 2. ตาราง field และ parameter

| สัญลักษณ์ | ความหมาย | mass dim | อิสระ? |
|---|---|---|---|
| g_μν | metric | 0 | ใช่ |
| φ | response scalar (UET Φ) | 1 | field |
| χ_A (A=1,2) | O(2) matter doublet (UET C ในบาง lane) | 1 | field |
| κ | 8πG | −2 | ใช่ |
| Λ | cosmological constant | 2 | ถูกรวมเข้า Λ_eff |
| ε | "non-closure" nesting parameter | 0 | **ไม่อิสระ** (§5) |
| k | kinetic normalization ของ φ | 0 | **ไม่อิสระ** |
| ξ | curvature coupling | −2 | ถูกรวมเข้า ξ_c |
| φ\* | ตำแหน่งสมดุล | 1 | **ไม่อิสระ** (shift) |
| ρ\* | ความหนาแน่นพลังงานสมดุล | 4 | ถูกรวมเข้า Λ_eff |
| μ², λ_φ | mass และ quartic ของ φ | 2, 0 | ถูกรวมเข้า m_ψ², λ_ψ |
| Z | kinetic normalization ของ χ | 0 | **ไม่อิสระ** |
| m², λ_χ | mass และ quartic ของ χ | 2, 0 | ถูกรวมเข้า m_χ², λ_χ̃ |
| h | portal coupling | 1 | ถูกรวมเข้า g_c |

## 3. คลาสทฤษฎีที่รู้จักแล้วที่ใกล้ที่สุด

**Scalar-tensor gravity ที่มี non-minimal coupling แบบกำลังสอง (`ξψ²R`) บวก O(2)/complex scalar ที่ต่อกันผ่าน trilinear portal**

เมื่อเปลี่ยนเป็น canonical field ψ = √(εk) δ และ χ̃ = √Z χ action จะกลายเป็น (ตรวจด้วย sympy แล้ว residual = 0):

```
L = (1 + κ ξ_c ψ²)(R − 2Λ)/(2κ) − ½(∇ψ)² − ½ m_ψ² ψ² − ¼ λ_ψ ψ⁴
    − ½(∇χ̃)² − ½ m_χ² |χ̃|² − ¼ λ_χ̃ |χ̃|⁴ + ½ g_c ψ |χ̃|² − ε ρ*

ξ_c = ξ/(κk)   m_ψ² = μ²/k   λ_ψ = λ_φ/(εk²)   g_c = h √(ε/k) / Z
m_χ² = m²/Z    λ_χ̃ = λ_χ/Z²  Λ_eff = Λ + κ ε ρ*
```

ทฤษฎีนี้อยู่ในคลาสเดียวกับ:
- **Damour–Esposito-Farèse (DEF)** spontaneous scalarization (F ∝ 1 + ξψ²) ซึ่งศึกษาไว้ตั้งแต่ปี 1993
- non-minimal scalar แบบ Higgs-inflation (ξψ²R)
- scalar portal ไปยัง complex scalar sector

## 4. สิ่งที่ต่างจากคลาสนั้น

**ยังไม่มี (none yet)** ที่ระดับ action
- ความต่างที่ผู้เขียนตั้งใจอยู่ในชั้น 2–3 ของ [`AUTHOR_PROPOSITION.md`](AUTHOR_PROPOSITION.md) ซึ่งยังไม่ได้แปลงเป็นสมการ
- ส่วน UET ที่เพิ่มเข้ามาอีก ได้แก่ R_gen, R_obs, trace และ observer record ถูกประกาศไว้ว่า **ไม่มี feedback** เข้า dynamics จึงไม่เปลี่ยน prediction ใด ๆ ของ action นี้
- Dissipative sector (SK/KMS) ยังไม่ได้อยู่ใน action
- ความต่างจากคลาสมาตรฐาน ถ้ามีจริง ต้องมาจาก (ก) dissipative/open-system sector หรือ (ข) lane mapping ที่ให้ observable ใหม่ ทั้งสองอย่างยังเป็น L0

## 5. Parameter ที่ซ้ำซ้อน และผลต่อ "GR limit"

- **k, Z, φ\*** ถูกดูดซับด้วยการ normalize และ shift field ทั้งหมด
- **ε ไม่ใช่ coupling ทางกายภาพที่แยกออกมาได้** มันปรากฏเฉพาะในชุด λ_ψ, g_c และ Λ_eff
- **ข้อค้นพบสำคัญ:** ที่ค่า parameter เดิมคงที่ เมื่อ ε → 0⁺:
  - ξ_c และ m_ψ² **ไม่เปลี่ยน**
  - g_c → 0
  - λ_ψ → ∞ (strong coupling)
- ดังนั้นเมื่อ ε เป็นค่าบวกใด ๆ ยังคงมี scalar ที่แพร่กระจายได้ มี mass m_ψ และ non-minimal coupling ξ_c ที่ไม่ขึ้นกับ ε
- จุด ε = 0 เป็น**จุดเสื่อม (degenerate point)** เพราะ kinetic term ของ φ หายไป ไม่ใช่ limit ที่ต่อเนื่องไปถึง GR
- ผล "exact GR null at ε = 0" ในโค้ดเดิมจึงเป็นจริงแบบ tautology (§6 ของ standard) และ**ไม่ได้แสดงว่าทฤษฎีลดรูปเป็น GR อย่างต่อเนื่อง**
- Limit ที่มีความหมายในตัวแปร canonical คือ ξ_c → 0 และ g_c → 0 (decoupling) ซึ่งจะเหลือ GR + scalar ที่ไม่ได้ต่อกับอะไร

## 6. Prediction ที่วัดได้ (ผู้สมัคร ยังไม่ได้คำนวณ)

| observable | ระบบ | หมายเหตุ |
|---|---|---|
| PPN γ − 1 | ระบบสุริยะ (Cassini) | รอบ vacuum ที่ ψ = 0 จะได้ F′ = 0 scalar จึงไม่ต่อกับ T ในอันดับเชิงเส้น ดังนั้น **γ = 1 ในอันดับแรก** (W5 ยืนยันแล้ว: α₀ = 0 จึงได้ γ − 1 = 0, ระดับ L1) เป็นการทดสอบที่ผ่านแต่ไม่ได้แยกแยะอะไร ใช้เป็น sanity check เท่านั้น |
| Spontaneous scalarization ของดาวนิวตรอน, dipole radiation ใน binary pulsar | 7 binary pulsar (ZFKSW22) | **ช่องทดสอบที่คมที่สุดของคลาส DEF** W5 map ได้ **β₀ = −2ξ_c** และ α₀ = 0 (L1, `C_UET_DEF_MAPPING`) scalarization ต้องการ β₀ ≲ −4 คือ ξ_c ≳ 2 เมื่อ m_ψ เบาพอ ดูแหล่งอ้างอิงใน [`01_contracts/BINARY_PULSAR_PILOT_SOURCES.md`](01_contracts/BINARY_PULSAR_PILOT_SOURCES.md) **T001 (L2, CONSTRAINT, 2026-11-09): ξ_c ∈ [2.0, 2.4] ถูกตัดทิ้งเมื่อ m_ψ ≤ 2.5×10⁻¹⁸ eV** |
| Fifth force ระยะสั้น (Eöt-Wash) | ห้องปฏิบัติการ | ไวเฉพาะเมื่อ background ψ ≠ 0 หรือ matter ปกติต่อกับ ψ ซึ่ง action นี้ไม่มี จึงคาดว่าไม่ได้ข้อจำกัด |
| ความหนาแน่นพลังงานมืด / w(z) | cosmology | ψ ที่เลื่อนจาก 0 ทำให้ G_eff ขึ้นกับเวลา ต้องใช้ background FRW (Topic 0.3) |

**ผู้เขียนตัดสินใจ (2026-11-08):** pilot หลักของ W5–W6 คือ **binary-pulsar scalarization bounds** ส่วน Cassini ใช้เป็น sanity check เท่านั้น เหตุผลคือในการทดสอบนี้ทฤษฎีมีโอกาสตกจริง

## 7. Lane mapping (ตามสัญญาเดิม ไม่เพิ่มใหม่)

| lane | สัญลักษณ์ UET | ปริมาณมาตรฐาน | สถานะ |
|---|---|---|---|
| phase | C | amplitude ของ order parameter \|χ\| | conditional |
| charge | C | Noether charge density N⁰ ของ global O(2) | conditional |
| response | Φ | φ (หรือ ψ canonical) | candidate |
| response | Π | ∂_t φ | นิยาม |
| He-4 (Topic 13) | O(2) sector | superfluid order parameter | **ไม่ได้มาจาก action**: lane χ = อะตอม He-4 ที่ tree level `FAILED` ใน T015 (2026-11-16) |
| สสาร (ทาง B, 2026-12-10) | C, χ | สสารธรรมดา = fermion ของ SM; χ = สนามพลังงานต่ำของของประกอบที่เป็น boson | ผู้เขียนเลือก |

C ไม่ใช่มวลโดยทั่วไป และ Φ ไม่ใช่ metric

**ผู้เขียนตัดสินใจ (2026-11-16):** Φ ของ topic 13 (superfluid fraction ของ He II ที่ได้ e0 และ Z_Φ จากการ calibrate) เป็น **phenomenological closure นอก action** ไม่ใช่ตัวแปรของ action
ชั้น SI ของ action ตอบได้แล้วโดยไม่ต้องใช้ E_ref (`R_SI1_PARENT_ACTION_SI`) และหยุดไล่ data package ของ graphite เพื่อปิด SI anchor ของ topic 13
รายละเอียด: [`docs/meta/SI1_PARENT_ACTION_SI_DRAFT_2026-11-16.md`](../docs/meta/SI1_PARENT_ACTION_SI_DRAFT_2026-11-16.md)

## 8. อนุมัติ

อนุมัติโดยผู้เขียน (santxkoz) เมื่อ 2026-11-08 บันทึกไว้ใน `theory_card.json` ฟิลด์ `approval`
**แก้ไข 2026-12-10:** ผู้เขียนอนุมัติในแชตให้เพิ่มส่วนสสารทาง B (§1b) เลขรุ่นของการ์ดคงเป็น 1 เพื่อให้ Test Card เดิมอ้างถึงได้

การอนุมัติหมายถึงยอมรับ**ว่าการ์ดบรรยายทฤษฎีปัจจุบันถูกต้อง** ไม่ได้หมายความว่าทฤษฎีถูก
