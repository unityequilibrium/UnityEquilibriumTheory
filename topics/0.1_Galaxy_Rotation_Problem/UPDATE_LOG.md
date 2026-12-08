# Update log: topic 0.1 (Research Standard v2)

## 2026-11-30 — Field map of galaxy rotation
ทำ: แผนที่สาขา (Doc/LITERATURE_MAP_GALAXY_ROTATION_2026-11-30.md) จากบทคัดย่อ; ตรวจไฟล์ข้อมูลเดิม
ผล: แรง portal ของ Card v1 เล็กเกินตาม T016; ψ แบบ FDM แยกจาก CDM ด้วย SPARC ไม่ได้; ใกล้โจทย์ผู้เขียนสุดคือ Verlinde ซึ่งผลทดสอบยังขัดกัน; ไฟล์ SPARC เดิมไม่ใช่ค่าจริง
ระดับ: ไม่มี claim
ถัดไป: งบพลังงานของร่องรอย (คำถามที่ 1 ในแผนที่)

## 2026-11-30 — Can the energy of the trace supply the missing gravity? (wave GT1)
ทำ: GR ทรงกลมสนามอ่อน ร่องรอยที่ไหลออกและที่ค้างอยู่ ตรวจกับ Vaidya แบบตรง; AI อ่าน "เงาข้อมูล" เป็นพลังงาน
ผล: รูปเส้นแบนได้จริง (V² = 2GL/c³) แต่ต้องเผามวล-พลังงานทั้งดาราจักรใน 2R/c (32–294 พันปี); ร่องรอยค้างจากการหลอมไฮโดรเจนเพิ่มได้ไม่เกิน 2.9% แต่ต้องการราว 3–5 เท่าขึ้นไป
ระดับ: C_TRACE_ENERGY_BUDGET → L1_CONSISTENT; ไม่ UET-distinct; สิ่งที่ตกคือการอ่านแบบพลังงาน
ถัดไป: entropy แบบไหนให้แรงเพิ่ม (คำถามที่ 2 ในแผนที่)
commit: bcfcec429 (code) + this commit (records)

## 2026-11-30 — Which entropy assumption gives an extra pull? (wave EN1)
ทำ: ตรวจ 3 ทางจากวงการ (AI เลือก): entropy ตามรูปทรง, อุณหภูมิ de Sitter–Unruh, Verlinde และถามว่าพลังงานมาจาก Λ ได้ไหม
ผล: เงื่อนไขคือแรงเพิ่มต้อง ∝ √มวล (p = 0.538 ± 0.023); A ได้ ∝ มวล; B ได้ √ แต่ a0 เกิน 7–9 เท่าและชนขอบดาวเสาร์; C ขนาดใกล้แต่ √ มาจากการถืออสมการเป็นสมการ; Λ ในพื้นที่จ่ายไม่พอในรัศมีไม่กี่ Mpc
ระดับ: C_ENTROPY_EXTRA_PULL → L1_CONSISTENT; ไม่ UET-distinct; ไม่ได้ตัด entropy แบบอื่น
ถัดไป: ขั้นใดที่ให้ √ โดยไม่ต้องเพิ่มสมมติฐาน หรือพักสายนี้
commit: 36ab91a95 (code) + this commit (records)

## 2026-11-30 - Wave NM1: traces of energy use are not the missing gravity (L1)

- Topic 0.1. Code: `core/03_lanes/persistence/uet_burn_gravity.py`, 65 physics tests, 10 mutations caught. Claim `C_BURN_GRAVITY`.
- Derived: In general relativity with conserved energy-momentum, energy use moves gravity and adds none: trapped light and its walls have no net stress, escaping light lowers the mass.
- Limits: Closes one route with its conditions; not a failure of any registered claim. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.
