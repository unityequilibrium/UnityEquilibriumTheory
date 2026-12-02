# CORE_MAP: สมการหลักของ UET อยู่ไหน อะไรคือของจริง อะไรคือของเก่า

> เขียนเมื่อ 2026-11-10 ตามที่ผู้เขียนสั่ง ทุกพาธในไฟล์นี้ตรวจแล้วว่ามีอยู่จริงในรีโพ ณ วันที่เขียน · อัปเดตตารางผลทดสอบให้ครบ T001–T020 เมื่อ 2026-11-17 · เพิ่ม T021–T023, ชั้น 3 = Lotka–Volterra และผลการจัด core เมื่อ 2026-11-18
> ไฟล์นี้เป็น**แผนที่** ไม่ใช่หลักฐาน ระดับหลักฐานของแต่ละข้ออ้างดูที่ [`docs/standard/claims.json`](../docs/standard/claims.json) เท่านั้น
> **โค้ดและเทสต์ของสมการหลักอยู่ใน `core/` ทั้งหมด** ส่วน `docs/standard/` เป็นสมุดบันทึกกลาง (Test Card ที่ล็อกเกณฑ์ไว้ก่อนรัน, ผลลัพธ์, ระดับหลักฐาน) ตามที่ Standard v2 กำหนด สรุปผลทุกตัวอยู่ในหัวข้อ 3 ของไฟล์นี้
> ถ้าไฟล์นี้ขัดกับ `docs/STANDARD.md` ให้ถือ `docs/STANDARD.md`

## 1. อ่านตามลำดับนี้

| ลำดับ | ไฟล์ | บอกอะไร |
|---|---|---|
| 1 | [`AUTHOR_PROPOSITION.md`](AUTHOR_PROPOSITION.md) | เจตนาและตรรกะ 10 ข้อของผู้เขียน (แหล่งเดียวของเจตนา) |
| 1b | [`THOUGHT_EXPERIMENT.md`](THOUGHT_EXPERIMENT.md) | thought experiment "สิ่งที่เห็นคือบันทึกของอดีต" เวอร์ชัน 3 (ฉบับเดิมอยู่ใน `08_history/research_notes/` ของ tag `archive/legacy-2026-11`) |
| 2 | [`THEORY_CARD.md`](THEORY_CARD.md) | **สมการหลักของชั้น 1** (parent action) พร้อมสถานะและพารามิเตอร์ที่ซ้ำซ้อน |
| 3 | [`FIDELITY_MATRIX.md`](FIDELITY_MATRIX.md) | ตรรกะแต่ละข้อของผู้เขียนตรงกับสมการไหม (ตรง 8 ข้อ) |
| 4 | [`SYNTHESIS_AUDIT.md`](SYNTHESIS_AUDIT.md) | หลักการที่ยืมจากทฤษฎีอื่นใช้ถูกเงื่อนไขไหม และขอบเขตของกฎรวม |
| 5 | [`../docs/STANDARD.md`](../docs/STANDARD.md) | มาตรฐานวิจัย (ระดับหลักฐาน, Test Card) |
| 6 | [`CORE_ALIGNMENT_REGISTER.md`](CORE_ALIGNMENT_REGISTER.md) | ป้ายของทุกไฟล์ใน core: A ใช้ต่อ, B พัฒนาต่อ, C เก็บเป็นประวัติ, D โครงสร้าง |

## 2. สมการหลักอยู่ที่ไหน (แยกตามชั้น)

**สำคัญ: สมการหลักยังไม่ใช่สมการเดียว** ชั้น 1 เป็น action ที่ derive แล้ว ชั้น 2 derive จาก action ได้แล้วหนึ่งช่องทาง (χ เป็นแหล่งความร้อนให้ φ, 2026-11-18) ส่วนชั้น 3 derive ได้แค่อัตราการจับทรัพยากรกับอัตราการตาย (2026-11-19) อัตราการรั่ว δ derive ได้ (2026-11-19) **อัตราการเติม S ไม่ได้มาจาก action เป็นค่าที่ขอบเขตกำหนด ส่วนชุดโหมดยังไม่ได้ derive**

### ชั้น 1: สสารแลกเปลี่ยนกับโครงสร้างของ space (parent action)

| อะไร | ไฟล์ |
|---|---|
| สมการ (action + สมการเคลื่อนที่ 3 ชุด) | [`THEORY_CARD.md`](THEORY_CARD.md) |
| โค้ดสมการ | `02_equations/covariant/uet_covariant_matter.py`, `uet_covariant_response.py`, `uet_covariant_parent.py`, `uet_covariant_balance.py` |
| แปลงเป็นทฤษฎี scalar-tensor (DEF) | `02_equations/covariant/uet_scalar_tensor_mapping.py` |
| ตัวตรวจว่าสมการถูก (sympy) | `05_tests/physics/test_parent_derivation.py`, `test_parent_offdiagonal.py`, `test_exchange_identity.py`, `test_def_mapping.py` |
| symmetry และกฎอนุรักษ์ (Noether, 2026-11-19) | `03_lanes/symmetry/uet_noether.py`: ประจุ O(2) อนุรักษ์แม้มี portal, generalized Bianchi identity ของ diffeomorphism ถือใน metric ที่ไม่สม่ำเสมอ ขึ้นกับครบ 4 พิกัด และมีพจน์ครบทั้ง 10 ตัว จึงอนุรักษ์พลังงาน-โมเมนตัมรวม, E, P และประจุ boost บน lattice 1+1 และโมเมนตัมเชิงมุมบน lattice 2+1 ลู่เข้าอันดับ 2 (`C_NOETHER_COVERAGE`, L1; ตัวตรวจ `05_tests/physics/test_noether.py`) |
| ตัวพยายามทำให้พัง | `05_tests/physics/test_stability_attacks.py`, `test_portal_fifth_force.py`, `test_fidelity_static_vacuum.py` |
| โมดูลเสริม (vacuum, fifth force) | `03_lanes/scalar_tensor/uet_vacuum_structure.py`, `uet_portal_fifth_force.py` |
| ฉากหลังจักรวาล FRW (2026-11-24) | `03_lanes/scalar_tensor/uet_frw_background.py`: ψ = 0 คือ ΛCDM; ψ ที่ถูกปล่อยให้ไหล (thawing) ให้ w(a) แบบ quintessence; ξ_c = 0 ไม่มีทาง w < −1; ξ_c > 0 ยังมีช่วง phantom ในอดีต (1+w ถึงอย่างน้อย −0.086) ที่ Cassini และ LLR ยอมให้ และจบที่ z ≈ 1.5–2.2 (`C_C1_FRW_DARK_ENERGY`, L1; ตัวตรวจ `05_tests/physics/test_frw_background.py`) |
| ฉากหลังถึงยุค CMB (2026-11-26) | `03_lanes/scalar_tensor/uet_frw_cmb.py`: ใส่รังสีและปล่อย ψ ในยุครังสี; ξ_c = 0 ได้ w(a) เท่าเดิม, ξ_c ≠ 0 ขยับ w0 ได้ถึง 0.05; มุม θ* ของ CMB ขยับจาก ΛCDM +0.57% ที่จุดดีสุดของ T040 (ความหนาแน่นคงที่) | C_C2_FRW_CMB_ANGLE (L2, T041) |
| การเติบโตของโครงสร้าง (2026-11-26) | `03_lanes/scalar_tensor/uet_frw_growth.py`: G ที่สสารรู้สึก (quasi-static) และการเติบโตเชิงเส้นบนฉากหลัง C2; ที่จุดดีสุดของ T041 โตช้ากว่า ΛCDM 0.44%, จุดอื่นที่ผ่านขอบเขตวันนี้ช้ากว่า 1.5–4.3% | C_C3_FRW_GROWTH (L1) |
| สมมาตรของสเกล (2026-11-27) | `03_lanes/scalar_tensor/uet_scale_symmetry.py`: บังคับสมมาตรของสเกลกับ action แม่โดยไม่เพิ่มพจน์ เหลือพารามิเตอร์ไร้มิติ 3 ตัวกับสเกลเดียว แต่ portal และพลังงานมืดแบบ thawing หายไป, เป็น Brans-Dicke ที่ Cassini บังคับ ξ_c ≤ 5.75e-6 | C_S1_SCALE_INVARIANT_RESTRICTION (L1) |
| attractor และค่าเริ่มต้น (2026-11-27) | `03_lanes/scalar_tensor/uet_attractor.py`: ศักย์ของ action แม่ไม่มี tracker จึงได้ 1 + w0 = 0.256 ψ_i² (ψ_i ยังอยู่); ถ้าเอาสมมาตรของสเกลแล้วเหลือแค่พจน์มวล จะได้ exponential (cosmon) ที่ลบ ψ_i ได้ แต่ Cassini ทำให้ 1 + w ≤ 7.7e-6 | C_D1_ATTRACTOR_INITIAL_CONDITIONS (L1) |
| การคัดสรรกับสเกล (2026-11-27) | `03_lanes/scalar_tensor/uet_selection_of_scale.py`: ในจักรวาลเดียว การคัดสรรด้วยการคงอยู่เลือกได้แค่สถานะ ไม่ใช่ค่าคงที่ของ action; สเกลเดียวของ S1 เป็นทิศราบ การคัดสรรจึงเป็นกลาง; ถ้ามีพจน์มวล มวล Planck จะลอย dG/dt/G ≤ 2.3e-5 H | C_C1_PERSISTENCE_SELECTS_STATES_NOT_COUPLINGS (L1) |
| RG และการปิดของ action (2026-11-27) | `03_lanes/scalar_tensor/uet_rg_closure.py`: fixed point ผูกได้แค่ค่าไร้มิติ (λ_ψ, λ_χ, ξ_c) ไม่แตะ Λ_eff, m_ψ, m_χ, g_c; การ์ดไม่ปิดภายใต้ renormalization เพราะ β ของ ξ_χ ที่ 0 = −λ_χ/(12π²) ทำให้เกิดพจน์ ξ_χ\|χ\|²R | C_B1_RG_FIXES_ONLY_DIMENSIONLESS (L1) |
| Higgs-dilaton (sandbox, 2026-11-27) | `03_lanes/scalar_tensor/uet_higgs_dilaton_sandbox.py`: เพิ่ม ξ_χ\|χ\|²R และ portal แบบ quartic (ไม่ใช่การ์ด): พารามิเตอร์เหลือไร้มิติ 5 ตัวกับสเกลเดียว การแลกเปลี่ยนกลับมา แต่มวลนิวคลีออนต้องใช้ α = 7.4e-38 ξ_ψ | C_A2_HIGGS_DILATON_EXTENSION (L1, sandbox) |
| portal ในจักรวาลวิทยา (2026-11-27) | `03_lanes/scalar_tensor/uet_portal_cosmology.py`: ถ้า ψ ตัวเดียวเป็นทั้งพลังงานมืดและตัวกลาง portal จะได้ coupled quintessence; ที่ขอบ MICROSCOPE แรงดันจาก baryon เป็น 2.5e-7 ของแรงของ ψ เอง และ 1 + w0 เปลี่ยน 5.1e-5 ของตัวมันเอง | C_J1_PORTAL_IN_COSMOLOGY (L1) |
| optomechanics เป็น lane ในแล็บ (2026-11-27) | `03_lanes/optomechanics/uet_optomechanics_lane.py`: x\|a\|² มีรูปเดียวกับ portal; backaction คือแรงเสียดทานของชั้น 2 (ฝั่งแดง) และ capture ของชั้น 3 (ฝั่งน้ำเงิน); threshold = R* ของชั้น 3; อัตราเย็นลงที่ −Δ กำหนด threshold ที่ +Δ โดยไม่มีพารามิเตอร์อิสระ | C_O8_OPTOMECHANICS_LANE (L1) |
| เทียบข้อมูลจริง | ทุกไฟล์อยู่ใน `03_lanes/scalar_tensor/`: T001 pulsar คู่ (`t001_binary_pulsar_constraint.py`), T005 fifth force (`t005_fifth_force_constraint.py`), T016 ดาวเทียม MICROSCOPE (`t016_microscope_portal.py`), T019 ช่วงระยะ 1 ซม.–100 กม. (`t019_portal_gap_rotwash.py`), T020 เส้นทาง ข กับ LLR (`t020_route_b_llr.py`) |
| ภาค χ (สสาร) เทียบข้อมูลจริง | T015 ฮีเลียมเหลว (`03_lanes/open_system/t015_he_ii_tree_level.py`) **FAILED** |

### ชั้น 2: ระบบเปิด เผาพลังงานอิสระ เขียนร่องรอย

| อะไร | ไฟล์ |
|---|---|
| derive จาก action (2026-11-18) | `03_lanes/open_system/uet_layer2_from_action.py`: ถ้าให้ χ เป็นแหล่งความร้อน φ จะได้แรงเสียดทานและสัญญาณรบกวนที่เป็นไปตาม KMS เอง แรงเสียดทาน γ(q,T) = Nσ²n(√(q²/4+M_χ²))/(16πq) โดย σ = h√ε/(Z√k) จึงไม่ใช่พารามิเตอร์อิสระอีกต่อไป (`C_L2_FROM_ACTION`, L1; ตัวตรวจ `05_tests/physics/test_layer2_from_action.py`) |
| กฎข้อ 2 จาก action (2026-11-18) | `03_lanes/open_system/uet_layer2_second_law.py`: spectral function เป็นบวก ความร้อนไหลจากร้อนไปเย็น การผลิต entropy ≥ 0 และโหมดที่สั่นแบบ coherent เผา F ด้วย P = ΓE เขียน P/(T ln2) บิต (`C_L2_SECOND_LAW`, L1) |
| เถ้ากับแสงเป็นบัญชีเดียว (2026-11-30) | `03_lanes/persistence/uet_ash_and_light.py`: แสง = เถ้า × (1 − f_ν) × <1/(1+z)>; พลังงานอิสระย้ายไปอยู่ในแสง; เถ้าเฉลี่ยของประชากรกำหนดด้วยกฎการเผาของชั้น 3 |
| ร่องรอยอยู่ในรังสี ไม่ได้อยู่ในสุญญากาศ (2026-11-30) | `03_lanes/open_system/uet_trace_in_radiation.py`: การเผาที่อนุรักษ์พลังงานไม่เปลี่ยน Λ; ร่องรอย D คงอยู่ต่อปริมาตรร่วมขณะจักรวาลขยาย และหายด้วยการเข้าสมดุลเท่านั้น; r ≤ 0.19 ε (μ), 0.55 ε (y) |
| รอยต่อชั้น 2 กับชั้น 1 ผ่านขอบฟ้า (2026-11-30) | `03_lanes/open_system/uet_horizon_ledger.py`: σ = d/dt(S_ระบบ + A/4G) โดยไม่มี ψ; พื้นที่นับความร้อน ไม่ได้นับการเผา และใช้ได้ที่อุณหภูมิของขอบฟ้าเท่านั้น |
| สมการและโมเดล | `03_lanes/open_system/uet_layer2_dissipation.py` (ระบบปิดให้ระบบเปิดเอง), `uet_r3_trace_decomposition.py` (ร่องรอย = บันทึก + ความต่างศักย์), `uet_r1_writing_channels.py`, `uet_portal_drag.py`, `uet_portal_drag_bound.py` (ขอบเขตของแรงลาก portal จากการที่วงโคจรอยู่รอด) |
| ตัวตรวจ | `05_tests/physics/test_layer2_dissipation.py`, `test_r3_trace_decomposition.py`, `test_r1_writing_channels.py`, `test_distinctness.py` |
| เทียบข้อมูลจริง | T006 ดวงอาทิตย์ (`t006_solar_mass_loss.py`) |
| ของเก่าที่ยังอยู่ | `02_equations/covariant/uet_covariant_open_system.py` (ระบบเปิดแบบเชิงเส้น ค่า `kms_residual` เป็น 0 เสมอโดยนิยาม จึงไม่ใช่ตัวตรวจจริง ดู FIDELITY_MATRIX) |

### ชั้น 3: การคัดสรรด้วยการบริหารทรัพยากร

| อะไร | ไฟล์ |
|---|---|
| derive จาก action (2026-11-19) | `03_lanes/persistence/uet_layer3_from_action.py`: อัตราการตาย 1/τ คืออัตราหน่วงของชั้น 2 อัตราการจับ a = −ρ_stream/(2w) มาจาก spectral function เดียวกัน แหล่ง χ ที่เท่ากันทุกทิศหน่วงได้อย่างเดียว กระแส χ ที่ไหลด้วย v ป้อนเฉพาะโหมดที่ w < vq (เงื่อนไข Cherenkov) และโหมดที่ R* ต่ำสุดชนะ (`C_L3_FROM_ACTION`, L1; ตัวตรวจ `05_tests/physics/test_layer3_from_action.py`) |
| BH2 หัวข้อ 0.2 (2026-11-30) | `03_lanes/persistence/uet_hole_engine.py`: ถัง 3 ส่วน: แผ่ออก / เก็บเป็นการหมุน / ล็อกเป็นพื้นที่; โหลดกำลังสูงสุดได้ 9.2% ของมวล และหลุมดำเผาเท่าที่ให้ |
| SC1 หัวข้อ 0.22 (2026-11-30) | `03_lanes/persistence/uet_store_closure.py`: อาหารสม่ำเสมอ: R* = P/c ไม่ขึ้นกับขนาดทุน; ทุนมีค่าเมื่อขาดช่วง (1–2.5 เท่าของที่เผาในช่วงขาด) |
| KV1 หัวข้อ 0.13 (2026-11-30) | `03_lanes/open_system/uet_horizon_ledger_scalar.py`: การ์ด v1/v2 เข้ากับแกนได้ในกรอบคลาสสิก โดยนับ F·A แทน A; แกนไม่ต้องใช้ ψ |
| NM1 หัวข้อ 0.1 (2026-11-30) | `03_lanes/persistence/uet_burn_gravity.py`: ผลลบ: ร่องรอยของการเผาที่อนุรักษ์พลังงานอธิบายมวลที่หายและ H₀ ไม่ได้ (รูปแบนถูก แต่เล็กไป 1e-8; H₀ ผิดเครื่องหมาย) |
| NL1 หัวข้อ 0.9 (2026-11-30) | `03_lanes/open_system/uet_shared_store.py`: ทุนร่วม T·I ไม่มีที่อยู่ เผาจากฝั่งเดียวได้โดยไม่ส่งสัญญาณ; ยังไม่ตอบว่าทำไมถึง 2√2 |
| RP1 หัวข้อ 0.11 (2026-11-30) | `03_lanes/persistence/uet_ripening_selection.py`: อยู่ด้วยกันได้เมื่อทุนใหญ่ต้องการอาหารแพงขึ้น (R* เพิ่มตามทุน) ไม่งั้นตัวใหญ่กินหมด |
| EQ1 หัวข้อ 0.14 (2026-11-30) | `03_lanes/persistence/uet_one_measure.py`: ตัววัดระยะห่างใช้ตัวเดียวได้ (relative entropy) แต่ค่าบำรุงรักษาเป็นอีกตัว รวมเป็นเลขเดียวไม่ได้ |
| GF1 หัวข้อ 0.13 (2026-11-30) | `03_lanes/open_system/uet_ledger_any_matter.py`: แกนใช้ได้กับแสงและเฟอร์มิออนโดยไม่ต้องเพิ่มใน action แต่ไม่กำหนดค่ามวลหรือ coupling ใดเลย |
| AG1 หัวข้อ 0.10 (2026-11-30) | `03_lanes/persistence/uet_scale_free_burn.py`: เลขยกกำลัง m ตัวเดียวบอกทั้งการเสื่อมตามเวลาและจำนวนที่เห็น (ปั่นป่วน ตกตะกอน ดาวแคระขาว การเรียนรู้) |
| **NV1 หัวข้อ 0.14/0.24 (2026-12-01)** | `03_lanes/observation/uet_news_value.py`: ค่าของข่าว ≤ เดิมพัน × √(I/2); ข่าวมีวันหมดอายุ หลังจากนั้นถ้าเชื่อว่าเป็นปัจจุบันจะเป็นโทษ; อายุข่าวที่รักษาข้อตกลงได้ = nV/((n−1)M) |
| **PS1 หัวข้อ 0.9/0.14 (2026-12-01)** | `03_lanes/open_system/uet_pair_store.py`: ทุนที่ขอบถือ T·I; รวมลำดับใดก็เท่ากัน; ที่เผาคือย้ายไปอยู่กับสิ่งแวดล้อม; ในสมดุลไม่เกินพลังงานที่จุดสัมผัส จึงบอกว่าเมื่อไรบวกทุนกันได้ |
| **HR1 หัวข้อ 0.26 (2026-12-02)** | `03_lanes/observation/uet_heat_reversal.py`: สองสิ่งที่รู้จักกัน (ข้อมูลร่วม) ทำให้ความร้อนไหลจากเย็นไปร้อนได้ ไม่เกิน −ΔI/(β_เย็น − β_ร้อน) ตรงกับ Micadei 2019 สมการ 5; การรู้จักแบบธรรมดาก็ทำได้; ทิศเวลาย้อนเฉพาะที่จ่ายด้วยทุนจากกรอบ (FR1) |
| **FR1 หัวข้อ 0.26 (2026-12-02)** | `03_lanes/observation/uet_frame_store.py`: กรอบ (สิ่งที่แยกออก) นับทุนได้ T·D ของช่องที่เห็น; กรอบละเอียดเห็นมากกว่า; ก๊าซผสมให้งาน W = TΔS กับกรอบที่แยกออกและศูนย์กับกรอบที่แยกไม่ออก (Jaynes 1992); การอ่านเพิ่ม T·I; อ่านแล้วล้างความจำขาดทุน T·H(M|X) จึงไม่มีกรอบไหนได้ของฟรี |
| **TR1 หัวข้อ 0.26 (2026-12-02)** | `03_lanes/observation/uet_trace_store.py`: ร่องรอยคือทุน T·D; พลังงานจากฝั่งร้อนเก็บได้ไม่เกินส่วน Carnot จึงเก็บข้อมูลได้ไม่เกินความไร้ระเบียบที่การไหลจะสร้าง (ตรงกับเพดานของ Rovelli 2022 เป็นตัวตน); ร่องรอยเล็กจางเร็วสองเท่าของการคืนสภาพ |
| **OS2 หัวข้อ 0.14 (2026-12-01)** | `03_lanes/persistence/uet_store_network.py`: โอกาสโดนขึ้นกับทุน (E[l(F)]); การโดนของคนหนึ่งคือมื้ออาหารของอีกคน (ได้ Lotka–Volterra); บ้านเดียวที่ทิ้งเดียวเหลือพวกเดียว; แสง ร่องรอย ความจุติดลบ |
| **OS1 หัวข้อ 0.14 (2026-12-01)** | `03_lanes/persistence/uet_one_store.py`: **สมการทุนเดียว**: ชั้น 3 เดิม, SC1, RP1, AG1, HS1 เป็นกรณีของมัน; อาหารกับที่ทิ้งเป็นเกณฑ์เดียว R(1−T_c/T_h) = (E[P]+hE[F])/E[c] |
| HS1 หัวข้อ 0.14 (2026-12-01) | `03_lanes/persistence/uet_house_store.py`: บ้านที่เป็นทุนหมดได้: กินหมดดีที่สุดเมื่อส่วนเหลือต่ออายุไม่ถึงครึ่งของทุน; ผู้แข่งต้องการมากกว่า; ข้อมูลเก่าอันตรายเมื่อคิดว่าเป็นปัจจุบัน |
| ของที่โคจรกับหลุมดำ (2026-11-30) | `03_lanes/persistence/uet_orbit_hole_exchange.py`: แลกพลังงานผ่านการเฉือนของขอบฟ้า; ไม่หมุน: หลุมดำรับ v⁸ ของพลังงานคลื่น; หมุนเร็วกว่าวงโคจร: หลุมดำให้; k₂Δt = R/60c |
| อยู่ด้วยเถ้าของกันและกัน (2026-11-30) | `03_lanes/persistence/uet_shared_ash.py`: ประชากรที่หมุนเวียนเถ้าตายแบบ exponential ที่ P/F; สองชนิดใช้เถ้าร่วม ตัวที่ R ต่ำหยุดตาย อีกตัวตายเร็วขึ้น 1 + (c₁/c₂)(N₁/N₂) เท่า (ล็อกคำทำนายก่อนเปิดข้อมูล) |
| อัตราเติมและรั่ว (2026-11-19) | `03_lanes/persistence/uet_layer3_supply.py`: แหล่งรั่วด้วย δ = n_sink⟨σv⟩ จาก quartic ของ χ (σ = 3λ²/(2πs)); S ไม่ได้มาจาก action; โครงสร้างอยู่ได้เมื่อ S > S* = δR*ₘᵢₙ (`C_L3_SUPPLY`, L1) |
| S ในระบบจริง (2026-11-19) | `03_lanes/persistence/uet_layer3_supply_chemostat.py`: ใน chemostat S = D·S0, δ = D และ 1/τ = D; เกณฑ์ S* = δR*ₘᵢₙ ใช้ได้กับการดูดซึมแบบอิ่มตัว (Monod) ไม่ใช่แค่แบบเส้นตรง; ไดอะตอมของ Tilman ที่ D = 0.25/วัน ต้องการ S* = 0.003–0.48 µM/วัน (`C_L3_SUPPLY_CHEMOSTAT`, L1) |
| ร่องรอยป้อนกลับ (2026-11-19) | `03_lanes/persistence/uet_layer3_trace_feedback.py`: ผู้เขียนกำหนดว่าร่องรอยเปลี่ยนสภาพแวดล้อมของระบบที่มาทีหลัง; ผู้ชนะไม่ใช่ R* ต่ำสุดเสมอไป แต่สลับที่ supply S_c, มี hysteresis ระหว่าง S_b ถึง S_c และระบบรุ่นหลังอาจต้องมีผู้บุกเบิก (`C_L3_TRACE_FEEDBACK`, L1; รูปสมการเป็นทางเลือกของ AI) |
| ร่องรอยในยีสต์ (2026-11-19) | `03_lanes/persistence/uet_layer3_trace_yeast.py`: กลูโคสที่ invertase ปล่อยคือร่องรอย; จุดพลิกความหนาแน่นที่ Dai et al. fit ไว้ ตรงกับกลูโคสราว 1.6 mM (ขอบบน) ซึ่งการวัดอัตราโตเทียบกลูโคสแยกต่างหากยืนยันหรือหักล้างได้ (`C_L3_TRACE_YEAST`, L1) |
| สมการและโมเดล | `03_lanes/persistence/uet_persistence_selection.py`, `uet_layer2_to_3.py` (อายุจากกฎการเผา), `uet_path_a_models.py`, `uet_layer3_lv_map.py` (ลดรูปเป็น Lotka–Volterra ของ Saavedra et al. 2025 ทีละเทอม) |
| ตัวตรวจ | `05_tests/physics/test_persistence_selection.py`, `test_layer2_to_3.py`, `test_r2_laser_selection.py`, `test_path_a_models.py`, `test_layer3_lv_map.py` |
| เทียบข้อมูลจริง | T002 และ T014 กระจุกดาว, T007 สาหร่าย, T008 ดาวแคระขาว, T009 ยูเรเนียม-234, T017 ยีสต์, T018 อายุนกและสัตว์เลี้ยงลูกด้วยนม **FAILED**, T021 การเปลี่ยนเทคโนโลยีแสงสว่าง, T023 ค้างคาวเทียบนก (`t002_*`, `t007_*`, `t008_*`, `t009_*`, `t014_*`, `t017_*`, `t018_*`, `t021_*`, `t023_*` ใน `03_lanes/persistence/`) |

### ชั้นสังเกต (thought experiment v3)

| อะไร | ไฟล์ |
|---|---|
| คำอธิบายและหลักการ P1–P4 | [`THOUGHT_EXPERIMENT.md`](THOUGHT_EXPERIMENT.md) |
| โมเดล | `03_lanes/observation/uet_observation_layer.py` (เวลาหน่วง, ช่องว่าง), `uet_shared_record.py` (บันทึกร่วมต้องมีการสัมผัสเชิงเหตุผล), `uet_estimators.py` (Markov กับ history), `uet_field_causality.py` (สนาม ψ แพร่ใน light cone), `uet_pulsation_timing.py` (P2 กับดาวเต้นในระบบดาวคู่), `uet_two_signal_contact.py` (P4 เมื่อสัญญาณสองตัวมีความเร็วต่างกัน: t = d/(c_a + c_b)), `uet_lorentz_time.py` (P3: boost, ความพร้อมกันสัมพัทธ์ dt' = −γβdx, ค่า Ives–Stilwell), `uet_rms_light_speed.py` (ความเร็วแสงสองทางในกรอบ Robertson–Mansouri–Sexl) |
| ตัวตรวจ | `05_tests/physics/test_observation_delay.py`, `test_shared_record_cone.py`, `test_markov_vs_history.py`, `test_field_causality.py`, `test_pulsation_timing.py`, `test_two_signal_contact.py`, `test_lorentz_time.py`, `test_rms_light_speed.py` |
| เทียบข้อมูลจริง | T010 GW170817 (`t010_gw170817_carrier_speed.py`): คลื่นความโน้มถ่วงกับแสงวิ่งเร็วเท่ากัน ตามที่ c_T = 1 กำหนด (derive ใน `05_tests/physics/test_tensor_speed.py`); T011 ดาวเต้นในระบบดาวคู่ (`t011_pulsation_delay_vs_rv.py`): ช่องว่างเฟส = อัตรา × อายุบันทึก (P2); T012 หน้าคลื่นสหสัมพันธ์ใน Bose–Hubbard quench (`t012_correlation_front_bound.py`): บันทึกร่วมต้องผ่านอดีตร่วม (P4); T013 Ives–Stilwell (`t013_ives_stilwell_lorentz_time.py`): การแปลงเวลาเป็นแบบลอเรนซ์ (P3 ในฐานะส่วนหนึ่งของการแปลงลอเรนซ์); T022 Michelson–Morley และ Kennedy–Thorndike (`t022_michelson_morley_kennedy_thorndike.py`): ความยาวและความเร็วก็เป็นแบบลอเรนซ์ ทำให้การแปลงลอเรนซ์ครบเมื่อรวมกับ T013 |

## 3. ผลการทดสอบกับข้อมูลจริงทั้งหมด (`docs/standard/`)

**นับรวม (2026-11-23):** 27 การ์ด (ไม่มีเลข T003, T004) · ผ่าน 17 · ไม่ชี้ขาด 6 (T002, T014, T023, T025, T026, T028) · **พัง 4 (T015, T018, T024, T027)** · ข้ออ้างใน claims.json 118 ข้อ (2026-12-02): L1 87, L2 25, FAILED 6 · ทุกตัวที่ผ่าน ฟิสิกส์มาตรฐานหรือ null ก็ผ่านด้วย จึง**ยังไม่มีการทดสอบไหนที่แยก UET ออกจากฟิสิกส์เดิมได้**

| Card | ชั้น | สรุป | ผล |
|---|---|---|---|
| T001 | 1 | pulsar คู่ตัด ξ_c ช่วง 2.0–2.4 | L2 constraint |
| T002 | 3 | สัดส่วนดาวในกระจุก | L2 INCONCLUSIVE (z = 2.05) |
| T005 | 1 | fifth force จำกัดการเชื่อม portal g_c | L2 constraint |
| T006 | 2 | การใช้พลังงานของดวงอาทิตย์เขียนลงแรงโน้มถ่วง | L2 PASS |
| T007 | 3 | สาหร่ายแข่งกันใน chemostat | L2 PASS |
| T008 | 3 | ความชัน luminosity function ของดาวแคระขาว | L2 PASS |
| T009 | 3 | ครึ่งชีวิต U-234 จากสมดุล เทียบกับวัดตรง | L2 PASS |
| T010 | สังเกต | บันทึกของเหตุการณ์เดียวผ่านคลื่นความโน้มถ่วงกับแสง (GW170817) วิ่งเร็วเท่ากัน | L2 PASS (ทฤษฎีใดที่มี c_T = 1 ก็ผ่าน) |
| T011 | สังเกต | เวลาหน่วงจากจังหวะการเต้นเท่ากับอายุบันทึกที่คำนวณจากวงโคจร RV อิสระ (P2) | L2 PASS (z = 0.04, 0.17; เวลาเดินทางของแสงมาตรฐานก็ผ่าน) |
| T012 | สังเกต | หน้าคลื่นสหสัมพันธ์หลัง quench ไม่เร็วกว่าขอบเขตอดีตร่วม c_a + c_b และเร็วกว่าขอบเขตสัมผัสตรง 3.9σ และ 6.0σ (P4) | L2 PASS (ฟิสิกส์ควาซิพาร์ติเคิลมาตรฐานก็ผ่าน) |
| T013 | สังเกต | ค่า Ives–Stilwell ของ ⁷Li⁺ ที่ β = 0.338 เป็น (1.47 ± 2.30)×10⁻⁹ ตรงกับศูนย์ที่การแปลงลอเรนซ์ต้องการ (P3) | L2 PASS (สัมพัทธภาพพิเศษมาตรฐานก็ผ่าน; ไม่แยกความพร้อมกันเดี่ยวๆ) |
| T014 | 3 | สัดส่วนดาวในกระจุก ด้วยข้อมูลที่ไม่ขึ้นกับ T002: ทำนาย R = 1.47 วัดได้ 1.31 ± 0.06 | L2 INCONCLUSIVE (z = 2.22) |
| T015 | 1 (ภาค χ) | เอา χ เป็นอะตอมฮีเลียม-4 แล้วทำนายความเร็วเสียงของฮีเลียมเหลว: ทำนาย 771–880 m/s วัดได้ 233 m/s | **FAILED** (ภาค χ แบบ tree level ใช้แทนฮีเลียมเหลวตรงๆ ไม่ได้) |
| T016 | 1 | ดาวเทียม MICROSCOPE จำกัด portal: g_c ≤ 1.16e-15 eV ที่ระยะ 1.9e8 m (แคบกว่า T005 ราว 12 เท่า) | L2 constraint |
| T017 | 3 | ยีสต์แบ่งตัวไม่สมมาตร: เวลาเพิ่มเป็นสองเท่าที่ทำนายตรงกับที่วัด 5 ระดับยา (z สูงสุด 1.81) | L2 PASS (ทฤษฎีประชากรมาตรฐานก็ผ่าน) |
| T018 | 3 | อายุยืนสูงสุดของนก 128 ชนิดและสัตว์เลี้ยงลูกด้วยนม 170 ชนิด เทียบกับ τ = F/P: พลังงานตลอดชีวิตต่อกรัมไม่คงที่ ความชัน −0.114 (95%: −0.140 ถึง −0.088) และนกใช้มากกว่า 2.47 เท่า | **FAILED** (กฎชั้น 3 ใช้กับอายุของสัตว์แต่ละตัวไม่ได้ในขอบเขตที่ผู้เขียนประกาศ) |
| T019 | 1 | การทดลอง Rot-Wash ปิดช่องว่างของ g_c ที่ระยะ 1 ซม.–100 กม.: g_c ≤ 1.3e-12 eV (ที่ 1 m ขึ้นไป) | L2 constraint |
| T020 | 1 (เส้นทาง ข) | ถ้าการเผาพลังงานเป็นประจุของ ψ โลกกับดวงจันทร์จะตกต่างกัน: LLR ให้ τ_β ≤ 4.61e15 s (1.46e8 ปี) | L2 constraint |
| T021 | 3 | เทคโนโลยีแสงสว่างที่เข้ามาแทนและอยู่รอด ไม่มีตัวไหนแย่กว่าตัวเดิมทั้งพลังงานและชั่วโมงทำงานต่อ lumen-hour (เวลานับเป็นทรัพยากร) | L2 PASS |
| T022 | สังเกต | Michelson–Morley และ Kennedy–Thorndike ในกรอบ RMS: z_MM 0.50, z_KT 1.30 (แก้การ์ดครั้งหนึ่งเรื่องความแม่นยำของตัวเลข ก่อนรันใหม่) | L2 PASS (สัมพัทธภาพพิเศษมาตรฐานก็ผ่าน) |
| T023 | 3 | ค้างคาวเทียบนก (ทุนพลังงานระดับสายพันธุ์): ค้างคาวสูงกว่าสัตว์เลี้ยงลูกด้วยนมอื่น 1.96 เท่า แต่ต่ำกว่านก (Δ −0.17) การบินอธิบายได้ราว 60% ของส่วนเกินของนก | L2 INCONCLUSIVE |
| T024 | 3 (หลายระบบ) | ช่วงห่างระหว่างนวัตกรรมแสงสว่างกับประชากรโลก: ความชัน −1.43 (95%: −2.14 ถึง −0.72) ไม่ตรงกับ −0.27 ของ Bettencourt แต่ตรงกับ −1 ของ Kremer | **FAILED** (UET ยืมหลักการของ Kremer แทน) |
| T029 | 3 (ตกร่วมกัน) | มวลที่หายตอนหลุมดำชนกัน (GWTC): 225/227 อยู่ระหว่าง 0.0572 η กับเพดานทฤษฎีบทพื้นที่ ไม่มีตัวไหนเกินเพดาน; มวลที่หายจริง 3.13 เท่าของส่วนหมุนเข้าหากัน | L2 PASS (GR ก็ผ่าน; แบบทดสอบอ่อน) |
| T040 | 1 (FRW) | w(a) ของ ψ แบบ thawing เทียบ DESI DR2 BAO + Pantheon+: Δχ² เทียบ CPL = 0.03, ดีกว่า ΛCDM 5.1; ไม่ใช่ผลเฉพาะ UET | L2 PASS |
| T041 | 1 (FRW + รังสี, C2) | w(a) ชุดเดียวกันเมื่อเพิ่ม CMB distance priors: Δχ² เทียบ CPL = 3.94 (เกณฑ์ 4), ดีกว่า ΛCDM แค่ 1.5; ไม่ใช่ผลเฉพาะ UET | L2 PASS (เฉียดเส้น) |
| T043 | 3 | ความชันของดาวแคระขาว 40 pc (blind ซ้ำ T008): 0.230 ± 0.014 เทียบ 0.286, |log10| = 0.094 (เกณฑ์ 0.1), ต่ำกว่า 2/7 อยู่ 3.9σ; เฉพาะ DA จะ INCONCLUSIVE; ไม่ใช่ผลเฉพาะ UET | L2 PASS (เฉียดเส้น) |

การ์ดอยู่ที่ `docs/standard/tests/` ผลอยู่ที่ `docs/standard/results/` ระดับของทุกข้ออ้างอยู่ที่ `docs/standard/claims.json` · การ์ด T001–T013 บันทึกพาธสคริปต์เดิมเป็น `docs/core/...` ซึ่งตอนนี้คือ `core/...` (ย้ายโฟลเดอร์ 2026-11-14)

**งานวิเคราะห์ที่ยังไม่ใช่การทดสอบ** (ไม่เปลี่ยนระดับหลักฐาน): topic 0.23 `Doc/STRESS_02`–`STRESS_09` (ขอบเขตชั้น 3, เส้นทาง ข, งบสารสนเทศ, ψ คืออะไร, ψ กับสุญญากาศควอนตัม, สี่จุดที่ UET อาจต่าง, การอยู่รอดของสายพันธุ์) และ topic 0.3 `Doc/ANALYSIS_PARENT_ACTION_EMG_2026-11-17.md` (parent action มีแบบจำลอง Early Modified Gravity ของ Hubble tension อยู่ในตัว) ทะเบียนสิ่งที่ทำให้ UET พังอยู่ที่ [`topics/0.23_Unity_Scale_Link/FALSIFICATION_REGISTER.md`](../topics/0.23_Unity_Scale_Link/FALSIFICATION_REGISTER.md)

## 4. ของเก่า: ยังอยู่ ห้ามลบ อ่านเป็นประวัติ

| ของ | สถานะ | เหตุผลที่ยังเก็บ |
|---|---|---|
| `02_equations/matter_space/uet_master_equation.py` (Master Equation 7 เทอม) | **ไม่ใช่สมการหลักปัจจุบัน** AUTHOR_PROPOSITION §5 ระบุว่าเทอม Natural Will / Game ไม่ได้ implement ตรรกะของผู้เขียน | contract และ test เก่าอ้างถึง |
| `topics/For Work/` (30 ไฟล์ ย้ายจาก `docs/topics/For Work/` 2026-11-19) | แทนที่แล้วบางส่วนโดย `docs/STANDARD.md` ดู `SUPERSEDED_BY_STANDARD_V2.md` ในโฟลเดอร์นั้น: ไฟล์โครงสร้าง topic, README โค้ด, ข้อมูล, template **ยังใช้** (§15 ของ STANDARD); คำสถานะและลำดับขั้นงานเดิม**ถูกแทนที่** | contract 6 ฉบับล็อก hash ของไฟล์เหล่านี้ ถ้าแก้เนื้อหาจะพัง (การย้ายไม่กระทบ เพราะ hash คิดจากเนื้อหาและ audit แปล path เดิมให้) |
| `00_governance/` (ยกเว้น calculation contract), audit script จำนวนมาก | ผลิตภัณฑ์ของระบบ gate เดิม (`LEGACY_UNREVIEWED`) | ใช้เป็นเครื่องมือวินิจฉัยได้ ไม่ควบคุมสถานะ; `07_artifacts/` และ `08_history/` ลบแล้ว 2026-11-27 (เก็บที่ tag `archive/legacy-2026-11`) เหลือเฉพาะไฟล์ที่ contract lock, checker ใน CI อ่าน หรือโค้ดของ topic 0.13 ใช้ |

## 5. กฎการแก้ไฟล์

- **ห้ามแก้** `topics/For Work/` และ `docs/scripts/audit/audit_calculation_completeness.py` (มี contract ล็อก hash ไว้ ถ้าแก้ contract เหล่านั้นจะกลายเป็น STALE) ดู AGENTS.md §6.3
- ข้ออ้างใหม่ต้องมี Test Card ที่ผู้เขียนอนุมัติก่อนรัน และ agent เลื่อนระดับเป็น L2 ขึ้นไปเองไม่ได้ (`docs/STANDARD.md` §4)
- สมการใหม่ต้องมี physics test ที่ derive จริง (`@pytest.mark.physics`)

## 6. ช่องว่างที่ยังเปิดอยู่ (ซื่อตรง)

1. **ชั้น 3 derive จาก parent action ได้เพียงบางส่วน** (2026-11-19: อัตราการจับ a_i และอัตราการตาย 1/τ_i มาจาก spectral function เดียวกับชั้น 2 ดู `03_lanes/persistence/uet_layer3_from_action.py`, `C_L3_FROM_ACTION`, L1; การสูญ δ derive ได้ใน `uet_layer3_supply.py` (`C_L3_SUPPLY`, L1) แต่อัตราการเติม S เป็นค่าจากขอบเขต และชุดโหมดยังไม่ได้) ชั้น 2 derive ได้แล้วหนึ่งช่องทาง (χ เป็นแหล่งความร้อนให้ φ ที่ one loop) ส่วน entropy production และ F ในหน่วยจริงยังต้องทำต่อ
2. **ยังไม่มีข้อทำนายเชิงตัวเลขที่ UET ต่างจากฟิสิกส์มาตรฐาน** (`C_B4_DISTINCTNESS_AUDIT`) ทุกชั้นลดรูปเป็นทฤษฎีที่มีอยู่แล้ว ส่วนที่เป็นของ UET คือการรวมสามสาขาและแผนที่ขอบเขต
3. ข้อ 7 ในตรรกะของผู้เขียน (ร่องรอยบน space) ตรงบางส่วน: ช่องแรงโน้มถ่วงมีหลักฐาน L2 (T006) แต่ยังไม่ได้ระบุว่าส่วนไหนเป็นของ UET เอง
4. **ชั้นสังเกตเชื่อมกับสมการหลักแค่เชิงเส้น** (สนาม ψ แบน 1+1D, O4) P1–P4 ทดสอบกับข้อมูลจริงครบแล้ว (T010–T013) โดย P3 ผ่านในฐานะส่วนหนึ่งของการแปลงเวลาลอเรนซ์ ไม่ใช่ความพร้อมกันเดี่ยวๆ
5. ยังขาดการทดสอบกับข้อมูลจริงในเรื่อง "ทรัพยากรถูกตรึงที่ R*" (เลเซอร์, chemostat) และ negative control ที่คมพอ
6. **(2026-11-17) ψ ยังไม่มีหลักฐานว่ามีอยู่จริง** การ์ด T005, T016, T019, T020 ให้แค่ขอบเขตบน ทุกข้อมูลเข้ากับ g_c = 0 ซึ่งตรงกับที่ผู้เขียนอธิบายว่าโครงสร้างของ space เป็นบันทึกของสิ่งที่เกิดขึ้นแล้ว ไม่ใช่แรง
7. **(2026-11-17) กฎชั้น 3 มีขอบเขตที่พังแล้ว** T018 แสดงว่า τ = F/P ใช้กับอายุของสัตว์แต่ละตัวไม่ได้ ระดับสายพันธุ์ทดสอบแล้วใน T023 (ค้างคาวเทียบนก): การบินอธิบายได้ราว 60% ของส่วนเกินของนก ผลไม่ชี้ขาด
8. **(2026-11-18) ชั้น 3 ลดรูปเป็น Lotka–Volterra ของ Saavedra et al. (2025) ทีละเทอม** (`C_L3_LV_MAP`, L1) ต่างกันสองจุด: แหล่งทรัพยากรเดียวทำให้เหลือผู้ชนะคนเดียว และอัตราการตายมาจาก P/F
