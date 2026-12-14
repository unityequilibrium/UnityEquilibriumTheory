# Stress test 13: ตรงไหนที่การรวมภาคต่าง ๆ บังคับให้เกิดความสัมพันธ์ใหม่

> **Topic 0.23** · ร่างโดย Claude 2026-11-27 · งานวิเคราะห์ (AI interpretation) มี wave ใหม่หนึ่งตัว (J1)
> **ที่มา:** ผู้เขียนถามว่า ถ้าฟิสิกส์มาตรฐานมีปัญหา ทำไม UET ถึงรวมเป็นสมการชุดเดียวได้ และการรวมนั้นมีความหมายอะไร (2026-11-27) แล้วสั่งให้วิจัยทางนี้ต่อ
> ตัวเลขทุกตัวมาจาก claim ใน `docs/standard/claims.json` หรือจาก wave J1

## 0. คำถาม

การเอาชิ้นส่วนของฟิสิกส์ที่มีอยู่มารวมเป็น action เดียวทำได้ ถ้าชิ้นส่วนเข้ากันได้ (ไม่ขัดกันที่ระดับคลาสสิก)
แต่การรวมจะ**ให้ของใหม่**ก็ต่อเมื่อการอยู่ด้วยกันบังคับให้เกิดความสัมพันธ์ที่ชิ้นส่วนแยกกันไม่มี
คำถาม: ใน UET มีจุดต่อ (junction) แบบนี้กี่ที่ แต่ละที่บังคับอะไร ใหญ่แค่ไหน และทดสอบได้ไหม

## 1. แผนที่จุดต่อ

ชนิดของความสัมพันธ์: **ค่า** = บังคับตัวเลข, **ความสัมพันธ์** = ผูกพารามิเตอร์อิสระเข้าด้วยกันแต่ไม่บอกค่า, **โครงสร้าง** = บังคับว่าต้องมีหรือไม่มีพจน์

| # | จุดต่อ | การรวมบังคับอะไร | ชนิด | ขนาด | ทดสอบได้? | null ก็ผ่าน? |
|---|---|---|---|---|---|---|
| 1 | gravity × χ | พจน์ ξ_χ\|χ\|²R ถูกสร้างใน one loop (β = −λ_χ/(12π²) ที่ ξ_χ = 0) | โครงสร้าง | ขึ้นกับ lane | ไม่ใช่ตัวเลขที่วัด แต่บอกว่าการ์ด v1 ไม่สมบูรณ์ | — (`C_B1_RG_FIXES_ONLY_DIMENSIONLESS`) |
| 2 | สมมาตรเดียวทั้ง ψ และ χ | m_χ²/M_Pl² = 2α/(ξ_φ + ξ_χα/λ_χ) | ความสัมพันธ์ | α ≈ 7.4e-38 ξ_φ สำหรับนิวคลีออน | ไม่ (ค่าของ α ไม่ถูกทำนาย) | — (`C_A2_HIGGS_DILATON_EXTENSION`, sandbox) |
| 3 | portal × gravity ในแล็บ | แรง Yukawa α = g_c²/(2κm_χ⁴), ระยะ 1/m_ψ | ความสัมพันธ์ | g_c ≤ 1.16e-15 eV ที่ระยะไกล | ทดสอบแล้ว (T005, T016, T019: L2 constraint) | ผ่าน (g_c = 0) |
| 4 | portal ในแล็บ × ชั้น 2 (แรงเสียดทานของ ψ) | แรงลาก = α² × dynamical friction ของ gravity; เวลาเสียดทาน > 60 ปีที่ขอบ T005 | ความสัมพันธ์ | Γ g_c² ≤ 9.1e-44 eV³ | ขอบบนจากวงโคจรดาวเคราะห์ (L1) | ผ่าน (`C_B5`, `C_B6`) |
| 5 | **portal ในแล็บ × จักรวาลวิทยา (ใหม่, J1)** | ψ ตัวเดียวทั้งสอง lane: baryon ดัน ψ ผ่าน portal (coupled quintessence) | ค่า (ภายใต้ขอบแล็บ) | c = 3.2e-6, แรงต่อแรงของ ψ เอง 2.5e-7 วันนี้, 1 + w0 เปลี่ยน 5.1e-5 ของตัวมันเอง | ไม่ได้ในทางปฏิบัติ (เล็กกว่าความแม่นของ BAO/SN/CMB มาก) | ผ่าน (`C_J1_PORTAL_IN_COSMOLOGY`) |
| 6 | ξ_c ร่วมกันใน Cassini, LLR, T001 และจักรวาลวิทยา | ใช้ขอบเขตของระบบสุริยะตัดจุดในกริดจักรวาลวิทยา | ความสัมพันธ์ (ใช้จริงแล้ว) | จุดดีสุด T041 ผ่านขอบ Cassini (γ − 1 = −1.4e-5) | ทดสอบแล้ว (T040, T041) | ผ่าน |
| 7 | action × ชั้น 2 | แรงเสียดทานแบบ ohmic ของ ψ ในอ่าง χ ได้จาก self-energy ของ action (σ = g_c); KMS และกฎข้อสองตามมาเอง | ความสัมพันธ์ (derive แล้ว) | สูตรเดียวกับ g_c ในแล็บ | ต้องมีระบบที่ทั้ง g_c และอัตราเสียดทานวัดได้ | ผ่าน (Caldeira-Leggett) (`C_L2_FROM_ACTION`, `C_L2_SECOND_LAW`) |
| 8 | action × ชั้น 3 | อัตราโต a_i R − 1/τ_i ได้จาก spectral function; λ_χ ตัวเดียวกำหนดทั้งการชนของ χ และอัตราสูญเสียของ pool δ | ความสัมพันธ์ (derive แล้ว) | δ = n⟨σv⟩, σ = 3λ²/(2πs) | เช่นเดียวกับข้อ 7 | ผ่าน (Tilman) (`C_L3_FROM_ACTION`, `C_L3_SUPPLY`) |
| 9 | ชั้น 2 × ชั้น 3 | τ = ∫dF/P จาก burn law | ความสัมพันธ์ (derive แล้ว) | — | ทดสอบแล้วในหลายระบบ (T002, T007, T017; T018 FAILED) | ผ่านทุกข้อที่ PASS (`C_B7_FREE_ENERGY_BURN`) |
| 10 | การใช้พลังงาน × gravity | ร่องรอยของพลังงานที่ใช้ถูกเขียนลง GM | ค่า | ตรงกับ GR | ทดสอบแล้ว (T006, L2 PASS) | ผ่าน (GR) |
| 11 | ชั้น 2 × ψ (เส้นทาง ข, ข้อเสนอ AI) | อัตราการทำลายพลังงานอิสระเป็น source ของ ψ | ค่า (ขอบบน) | τ_β ≤ 4.6e15 s | ทดสอบแล้ว (T020, L2 constraint) | ผ่าน (τ_β = 0) |

## 2. อ่านแผนที่ (AI interpretation)

**2.1 การรวมทำงานจริง** จุดต่อ 7, 8 และ 9 คือสิ่งที่ฟิสิกส์มาตรฐานไม่ได้ทำเป็นชุดเดียว:
ทฤษฎี field (ชั้น 1), open system แบบ Caldeira-Leggett (ชั้น 2) และ chemostat ของ Tilman (ชั้น 3) อยู่คนละสาขา
UET derive ชั้น 2 และ 3 ออกมาจาก action เดียวกัน ทำให้พารามิเตอร์ตัวเดียว (g_c, λ_χ) ต้องตรงกันข้ามชั้น นี่คือเนื้อหาของ synthesis

**2.2 แต่ทุกความสัมพันธ์ที่ถูกบังคับยังไม่ได้ให้ตัวเลขที่ทฤษฎีอื่นไม่มี** ด้วยเหตุผลหนึ่งในสามข้อ
- ผูกพารามิเตอร์อิสระเข้าด้วยกันโดยไม่บอกค่า (ข้อ 2, 3, 7, 8)
- มีค่า แต่ขอบเขตจากแล็บทำให้เล็กเกินกว่าจะวัดได้ (ข้อ 4, 5, 11)
- มีค่าที่วัดได้ แต่เป็นค่าเดียวกับฟิสิกส์มาตรฐาน (ข้อ 6, 9, 10)

**2.3 ข้อที่ใกล้เป็นการทดสอบของ UET เองที่สุด คือข้อ 7 และ 8 ในระบบที่เราควบคุม g_c และ λ_χ ได้**
- ในจักรวาลจริง g_c ถูกกดจนเหลือแทบศูนย์ แต่สมการชั้น 1 → 2 → 3 ไม่ได้บอกว่า χ ต้องเป็นนิวคลีออน
- ถ้ามีระบบที่ field สองตัวต่อกันแบบ trilinear และวัดค่า coupling ได้ (เช่น impurity ใน Bose-Einstein condensate หรือ phonon-polariton) ความสัมพันธ์ "อัตราเสียดทานของชั้น 2 = อัตราตายของชั้น 3 = ค่าที่ได้จาก coupling เดียวกัน" จะทดสอบได้โดยตรง
- lane He-4 (T015) ล้มไปแล้ว ต้องเลือก lane ใหม่ที่ tree level ใช้ได้ (ตรวจรูปข้อมูลก่อนร่างการ์ด)

## 3. คำตอบสั้นต่อคำถามของผู้เขียน

- รวมได้เพราะชิ้นส่วนเข้ากันได้ที่ระดับคลาสสิก ปัญหาใหญ่ของฟิสิกส์ (ลำดับขั้น, พลังงานสุญญากาศ, gravity ควอนตัม) ไม่ได้ทำให้ชิ้นส่วนขัดกันในช่วงนี้ แค่ติดมาด้วย
- การรวมบังคับความสัมพันธ์จริงอย่างน้อย 11 จุด แต่ทุกจุดตอนนี้เป็นความสัมพันธ์ระหว่างพารามิเตอร์อิสระ หรือเล็กเกินวัด หรือเท่ากับฟิสิกส์เดิม
- ที่ที่การรวมอาจให้ผลทดสอบได้เองคือการเชื่อมชั้น 1 → 2 → 3 ในระบบที่ coupling วัดได้ ไม่ใช่ในจักรวาลวิทยา

## 4. ขั้นต่อไป (เสนอ)

1. หาระบบในแล็บที่ map กับภาค ψ–χ ของ action ได้ที่ tree level และมีทั้ง coupling กับอัตราเสียดทาน/อัตราตายที่วัดแยกกัน (ตรวจรูปข้อมูลก่อน ไม่ร่างการ์ดจนกว่าจะรู้ว่าตัดสินได้)
2. ถ้าไม่มีระบบแบบนั้น จุดต่อ 7–8 จะเป็นความสัมพันธ์ภายในที่ทดสอบไม่ได้ และควรบันทึกตรง ๆ

## 5. อะไรเป็นการเลือกของ AI

รายการจุดต่อ 11 ข้อ (เลือกจาก claim ที่มีอยู่), การแบ่งชนิด, ตัวอย่างระบบในข้อ 2.3 และการให้ dark matter ไม่ต่อกับ portal ใน J1

## 6. ผลการหาระบบในแล็บ (เพิ่ม 2026-11-27, wave O8)

- ค้นสองกลุ่ม: cavity optomechanics และ BEC สองชนิด (Landau damping ของ phonon จากอีกองค์ประกอบ)
- **เลือก optomechanics** เพราะพจน์ปฏิสัมพันธ์ x|a|² มีรูปเดียวกับ portal ½ g_c ψ|χ|² ตรง ๆ (x ↔ ψ, โหมดแสง a ↔ χ ที่เป็น O(2)) และ g₀ วัดแยกได้
- map แล้ว (`C_O8_OPTOMECHANICS_LANE` L1): backaction ฝั่งแดงคือแรงเสียดทานของชั้น 2, ฝั่งน้ำเงินคือ capture ของชั้น 3, threshold ของ parametric oscillation คือ R* = 1/(aτ)
- **ความสัมพันธ์ข้ามชั้นที่ทดสอบได้:** coupling ตัวเดียวบังคับให้ Γ_opt(−Δ) = −Γ_opt(+Δ) อัตราเย็นลงที่วัดได้ที่ −Δ จึงทำนายจำนวนโฟตอนที่ threshold ที่ +Δ ได้โดยไม่มีพารามิเตอร์อิสระ
- ในวรรณกรรม optomechanics ก็ให้ความสัมพันธ์นี้ (null ผ่าน) และมีงานที่เขียน optomechanical oscillator เป็น laser rate equation อยู่แล้ว (Khurgin et al. 2012) ซึ่งตรงกับ `C_R2_LASER_LAYER3`
- **ยังไม่ได้ตรวจรูปข้อมูล:** ต้องหางานที่วัดทั้งอัตราเย็นลงและ threshold บนอุปกรณ์เดียวกันในรูปตาราง ไม่ใช่แค่กราฟ (บทเรียนจาก T034/T035)

## 7. ตรวจรูปข้อมูลของ lane optomechanics (2026-11-27, ปิดตัวเลขทุกตัว)

อ่าน HTML ของ ar5iv ในหน่วยความจำ แทนตัวเลขทุกตัวด้วย # และดูเฉพาะโครงสร้าง ไม่ได้บันทึกไฟล์ใด

| แหล่ง | มีอัตราเย็นลง (ฝั่งแดง) | มี threshold (ฝั่งน้ำเงิน) | รูปข้อมูล |
|---|---|---|---|
| Arcizet et al. 2006 (quant-ph/0607205) | มี เป็น noise spectrum ในรูป | เห็น instability แต่ไม่มีคำว่า threshold เลย | รูปเท่านั้น |
| Schliesser & Kippenberg 2010 (1003.5922) | สูตรและรูป | สูตร P_thresh; ตาราง 1 เป็นพารามิเตอร์อุปกรณ์หลายชนิด ไม่มี threshold หรืออัตราเย็นลง | ตารางพารามิเตอร์ ไม่ใช่ผลวัดคู่กัน |
| Schliesser et al. 2007 (0709.4036) | การเย็นลงแบบ resolved sideband | พูดถึง threshold แค่ว่าเกินไปแล้ว | รูป |
| Ma et al. 2007 (physics/0702252) | วัด mechanical Q ทั้งฝั่งแดงและน้ำเงิน ("ค่าตรงกัน") | "threshold ราว ### µW" ในข้อความ | ข้อความ ไม่มีตาราง |
| Jiang & Lin 2016 (Sci. Rep. 6, 36920) | อัตรา damping เทียบ detuning ในรูป | threshold ในบทคัดย่อ | รูป + ค่าเดียว |

**ข้อสรุป:** ยังไม่พบแหล่งที่รายงานอัตราเย็นลงที่ −Δ และ threshold ที่ +Δ บนอุปกรณ์เดียวกันเป็นตัวเลขในตาราง ข้อมูลส่วนใหญ่เป็นรูป
ถ้าร่าง Test Card ตอนนี้จะเสี่ยงตัดสินไม่ได้เหมือน T034/T035 จึง**ยังไม่ร่าง**

**สิ่งที่รู้แล้ว (เปิดเผย):** ตอนค้นเห็นตัวเลขในบทคัดย่อสองค่า คือ g₀ = 2π × 91 kHz (Sci. Rep. 2017, ผลึก optomechanics จาก CMOS) และ threshold 174 µW (Jiang & Lin 2016) ไม่ได้เปิดตารางหรือรูปของงานใด

**ทางต่อที่เป็นไปได้:**
1. ขอข้อมูลดิบจากผู้เขียนงาน หรือหา supplementary/data repository ที่มีตาราง (ต้องขออนุญาตก่อนดาวน์โหลด)
2. ใช้งานที่มีทั้งสองฝั่งในรูปเดียว แล้วอ่านจุดจากรูป ซึ่งต้องตกลงวิธีอ่านรูปใน Test Card ก่อนเปิด
3. ใช้ความสัมพันธ์ที่อ่อนกว่า: Ma et al. รายงานว่า mechanical Q ฝั่งแดงกับฝั่งน้ำเงิน "ตรงกัน" ซึ่งเป็นข้อความ ไม่ใช่ตัวเลข จึงใช้ทดสอบไม่ได้

## Addendum 2026-12-11: junction 12 and a new scan (Claude, autonomous mode)

**12. Λ × inflation (horizon slots).** One slot per Planck area (μ = 1) means the measured Λ fixes N* = 53.68–54.83. With α = 1 this gives r = 0.00399–0.00416 and T_rh ≈ 7×10¹²–2×10¹⁴ GeV.
- **Type:** value (a measured input gives a number in another field).
- **Testable:** yes.
  - n_s has already been tested: T048, L2, consistency.
  - r is preregistered as a blind card: T054, approved, waiting for data with σ(r) ≤ 0.002.
- **Is the null a pass?** No. Detecting r outside the band would make it FAIL.
- **What it chooses:** Higgs inflation, or the middle of the mixed Higgs–R² family, but not minimal R²; see `topics/0.26_Cosmic_Dynamic_Frame/Doc/NOTE_T054_WHICH_ALPHA1_MODEL_2026-12-11.md`.
- **Unresolved pressures:** the Higgs-mass stability bound for Higgs inflation, and the ACT n_s.
- **Why it differs from junctions 1–11:** it does not tie free parameters together (type 2.2a), and the lab does not suppress it (2.2b). It is the first value-type junction that can be FAILED by data the field does not use to fix the same number.

**Scan of the current 210 claims (2026-12-11).** I looked for other value-type junctions that use a measured input from one field to give a number in another field that the data do not yet fix.
- **None found beyond 12.**
- The candidates looked at, and why each does not qualify:
  - **ψ as both dark energy and portal (J1/T052):** already refuted by T052. It is not reused (STANDARD §16.4).
  - **Σ capped by the horizon capacity S_dS:** an inequality far from saturation (today's Σ is about 10¹⁰⁴ k against 3×10¹²² k [recall: Egan & Lineweaver 2010]). It is not testable.
  - **Clocks × MICROSCOPE (T053 × T051):** both are null, so the null passes.
  - **CosmIn 2017 one-ν:** excluded by n_s (C_COSMIN_2017_ONE_NU).
- **Where a new value junction could come from (AI reading):**
  - Only the seed (Λ) gives a fixed number that other fields leave free.
  - The next link in its chain is the T_rh it needs: (β, ξ) of Higgs–R² first, and then the Higgs self-coupling at the inflation scale, which the measured m_h and m_t fix.
  - Whether that region of the mixed model keeps the electroweak vacuum safe is a field question. It is unanswered in the papers read so far.

## Addendum 2026-12-12: junction 12 followed up, and junction 13 (Claude, autonomous mode)

**Junction 12, the chain followed (topic 0.26 note, addenda of 2026-12-12).**
- The electroweak vacuum question above now has a partial answer from the field. No tree-level threshold rescue exists, and the RG window in ξ²/α keeps λ > 0 above m_σ (2008.01096).
- The thermal stage passes: the bound is M_t < 174.7–175.2 GeV over the seed's T_rh band, against 172.57 GeV measured.
- Preheating is open but not pressing: no lattice run with a running, metastable λ exists. By the order of scales the condensate is gone about 6 e-folds before the Higgs valley would reach m_σ.
- No failure shown. Junction 12 stays as stated.

**13. MICROSCOPE × recombination (electron mass).** In route B every fermion mass carries s(ψ) through one linear coupling β_s, and MICROSCOPE bounds it at β_s ≤ 8.8×10⁻⁶ (T051).
- With V ≥ 0 the field moves at most √(6Ω) M per e-fold. So the electron mass can change by no more than |Δln m_e| ≤ 1.5×10⁻⁴ between z = 1090 and today, and m_e/m_p by no more than 1.0×10⁻⁴ (`core/03_lanes/scalar_tensor/uet_me_recombination.py`, ME1).
- **Type:** value. A lab bound gives a number in cosmology that CMB + BAO fits leave free: they allow, and some prefer, a shift of about 1%.
- **Testable:** yes, by the CMB fits' Δm_e/m_e. Current values:
  - DESI DR2: +0.0101 ± 0.0046 (2504.09136).
  - ACT DR6 + DESI DR2: +0.0081 ± 0.0046 (2508.09025).
  - Planck NPIPE / HiLLiPoP: −0.0063 to −0.0095 (2508.19081).
  - The data do not agree yet.
- **Is the null a pass?** Yes. A null result does not discriminate: the field's ΛCDM also gives Δm_e = 0.
- **What can fail:** a confirmed shift above 1.5×10⁻⁴ (in practice a > 3σ detection at the percent level) rules out route B as its source. The ξ_c coupling cannot stand in, because it is universal: it changes G, not m_e/m_p.
- **Why it differs from 12:** junction 12 can FAIL on a number the theory gives (r). Junction 13 can only FAIL on a detection. A detection would also need a mechanism that is not route B (a quadratic coupling, 2405.10358). That would be a rescue: STANDARD §16.4 would then require a new L0 claim with a prediction of its own.
- **Card:** none for now. A CONSTRAINT card is possible once a CMB m_e analysis is chosen in advance. The forecast is a consistency check only, because route B's prediction equals the ΛCDM null.

## Addendum 2026-12-13: junction 14, one ψ is both the dark matter and the ξ_c scalar (route A, AI choice)

**Junction.** If ψ is all of the dark matter, its amount (Ω_c) fixes ψ before oscillation. Its curvature coupling ξ_c then moves G at BBN. The neutron-star onset caps ξ_c > 0.
- Sources: BG1–BG3 in `core/03_lanes/scalar_tensor/`, and addenda 9–14 of `core/NOTE_WHAT_DARK_MATTER_CAN_BE_2026-12-12.md`.
- **Kind:** relation, since ρ_DM, ξ_c and G_BBN are tied together.
- **Size:** the window is about −2.3 to −2.9 up to +2.0 at 2×10⁻²⁰ to 2×10⁻¹⁹ eV.

**New number (BG3, 0.67 MeV, rate term included):** the BBN shift s = ΔG/G (sign aside) inside the window.

| ξ_c | −2 | −1 | −0.5 | −0.1 | +0.1 | +0.5 | +1 | +1.8 |
|---|---|---|---|---|---|---|---|---|
| s at 2×10⁻²⁰ eV | −1.05×10⁻² | −7.1×10⁻⁴ | −1.9×10⁻⁴ | −2.4×10⁻⁵ | 2.0×10⁻⁵ | 6.8×10⁻⁵ | 9.0×10⁻⁵ | 9.0×10⁻⁵ |
| s at 10⁻¹⁹ eV | −3.8×10⁻³ | −3.0×10⁻⁴ | −8.2×10⁻⁵ | −1.1×10⁻⁵ | 8.8×10⁻⁶ | 3.1×10⁻⁵ | 4.1×10⁻⁵ | 4.2×10⁻⁵ |

**Reading (AI):**
- **The positive branch hides.** For 0 < ξ_c < 1.8, below the neutron-star onset, s saturates at ≤ 9×10⁻⁵. The tachyonic kick after BBN makes ψ smaller at BBN the larger ξ_c is.
  - BBN would need G to about 10⁻⁴. Today's 2σ band is about ±5%.
  - The neutron stars see nothing below the onset.
  - So a positive ξ_c below about 1.8 is not reachable by any handle read so far.
- **The negative branch shows.** A BBN measurement of G at 1% reaches ξ_c ≈ −2, and at about 0.07% reaches −1.
- **Null passes:** yes, at today's precision.
- **What would fail route A here:**
  - a BBN G shift of more than about 1% in either direction at these masses;
  - scalarization seen with a light dark-matter scalar, which would place ξ_c ≳ 1.8 inside the excluded T001 band.
- **Not UET-distinct:** the field's quadratic-coupling dark matter (2006.04820) has the same structure. What is UET-specific is that the same ψ also carries the route-B charge β_s (≤ 8.8×10⁻⁶).
- **Null junctions found in the same pass** (no relation forced, recorded so they are not reopened):
  - ψ self-scattering in clusters: 10⁻¹⁰⁵ cm²/g (SI1, topic 0.15).
  - Muon g-2: 3×10⁻⁵¹ (MG1, topic 0.8).
  - Halos: ξ_c κρ/m² ≤ 3×10⁻¹⁹.

### Junction 14 follow-up (2026-12-13): can binary mergers see the hidden branch?
- **Source:** Palenzuela, Barausse, Ponce & Lehner 2014 (1310.4481), text read (figures not).
  - Neutron stars that do not scalarize alone can scalarize dynamically in a binary, once the binary's effective compactness reaches a threshold.
  - The threshold rises as |β̃| falls.
  - Clear departures from GR in the waveform appear "for β̃ ≲ −4.0". For β̃ = −4.0 they start near 800 Hz; for −4.2, near 600 Hz.
- **Mapping:** this assumes their β̃ is DEF's β₀. Their isolated-star onset near −4.5 for their equation of state is consistent with that. Then β₀ = −2ξ_c (C_UET_DEF_MAPPING) puts dynamical scalarization at ξ_c ≳ 2.0, against the static onset at about 2.17.
- **Reading (AI):** mergers lower the reach only slightly. The branch 0 < ξ_c < 1.8 stays hidden from BBN (shift ≤ 9×10⁻⁵), from isolated neutron stars, and from merger waveforms.
  - Within route (A), a positive ξ_c below about 2 is currently unfalsifiable by any handle read.
  - That is a weakness of route (A) as a scientific choice, not a failure.
  - Not UET-distinct.

### Junction 14 follow-up 2 (2026-12-13): does any principle pick the value of ξ_c?
- **Asymptotic safety** (Eichhorn, Pauly et al. 2020, 2009.13543; text read, figures not):
  - At the UV fixed point the non-minimal coupling vanishes.
  - The text finds "no indication" of a fixed point with finite ξ, so any finite value has to be generated along the flow.
  - Depending on the gravitational fixed-point values, ξ is either irrelevant (it stays near 0) or overlaps with a relevant direction (it stays free).
  - Neither case fixes the sign.
- **One-loop running** (B1, `uet_rg_closure.py`): β_ξ = 3λ_ψ(ξ − 1/6)/(8π²) (field sign convention). The quartic of ψ is λ_ψ = 0 (C1–C3 choice) or tiny (SI1: −24ξ_c m²/M̄² ≈ 10⁻¹¹⁰), so matter loops barely move ξ_c.
- **The two special values both sit inside the hidden region** (BG3, rate term on):
  - ξ_c = 0 (the asymptotic-safety value) gives s = 0.
  - The conformal value in UET's sign (ξ_c = −1/6): s = −4.3×10⁻⁵ at 2×10⁻²⁰ eV and −1.9×10⁻⁵ at 10⁻¹⁹ eV.
  - For comparison, +1/6 gives +3.1×10⁻⁵ and +1.4×10⁻⁵.
  - All four are far below BBN's ±5 % reach.
- **Reading (AI):**
  - No principle read so far picks ξ_c.
  - If a theory principle chose either special value, route (A) would sit where present data cannot see it.
  - The visible region |ξ_c| ≳ 1 needs ξ_c generated far from both values, which neither framework explains.
  - Not UET-distinct.
