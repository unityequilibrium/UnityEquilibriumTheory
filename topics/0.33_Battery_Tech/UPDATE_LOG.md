# Hardening Update Log: 0.33_Battery_Tech

## 2026-12-15 — เติมเอกสารให้ครบ tier B ตามแบบของ 0.29 (checklist 6 ข้อที่ผู้เขียนเลือก)
ทำ: เพิ่มส่วน Research questions (AI ร่าง) และบรรทัด LEGACY ใน README; เขียน Doc/FIELD_MAP.md; เพิ่มส่วนที่ 3 ใน LIMITATIONS.md; เพิ่มส่วนแก้ไขใน Data/DATA_MANIFEST.md
ผล: ครบทั้ง 6 ข้อของ checklist; เพิ่มข้อความอย่างเดียว ไม่ได้ลบอะไร
ระดับ: งานเอกสาร ไม่ได้เปลี่ยน claim หรือระดับ L; tier ใน topic_readiness.json ยังไม่ได้แก้
ถัดไป: แก้ tier ใน topic_readiness.json หลังทำครบทุกหัวข้อ

## 2026-12-14 — ความแข็งแรง ตัวเลขสุดท้ายของเส้นทางแบตเตอรี่เชิงโครงสร้าง
ทำ: คำนวณความแข็งแรงขวางแนวเส้นใยและจุดที่ชั้นนอกแกนแตกก่อน (first-ply failure) ของ layup ใน Code/03_Research/structural_battery_strength.py และ Doc/NOTE_STRUCTURAL_BATTERY_STRENGTH_2026-12-14.md
ผล: ค่าปรับด้านความแข็งแรงคือ 5.32 เท่า หนักกว่าด้านความแข็งเกร็งที่ 1.85 เท่าราวสามเท่า; layup ของรุ่น 2024 แตกที่ 92.8 MPa เทียบกับ 493.7 MPa ของธรรมดา ชิ้นส่วนที่จำกัดด้วยความแข็งแรงจึงขาดทุน 39.59 kg เทียบกับ 6.49 kg; อิเล็กโทรไลต์ต้องแข็งแรงขึ้นราว 4 เท่า (20 MPa) ถึงจะเท่าระดับความแข็งเกร็ง และเกิน 40 MPa ก็อิ่มตัวเพราะเส้นใยกลายเป็นตัวจำกัดแทน
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ตรวจวิธีผ่านสามข้อ (2200 MPa ตามแนวเส้นใย, 49 MPa ขวางแนว, 494 MPa ที่จุดแตกของธรรมดา ตรงกับที่วงการอ้าง [recall]); รันแรกให้ความเครียด 2.6 % ซึ่งเกินจุดขาดของเส้นใย จึงใส่เพดานแล้ว
ถัดไป: เส้นทางนี้ตอบครบแล้ว ลำดับเป้าหมายคือรักษาเส้นใยให้รับแรง แล้วเพิ่มความแข็งแรงอิเล็กโทรไลต์ 4 เท่า แล้วค่อยไล่ Wh/kg

## 2026-12-14 — 76 GPa เป็นค่าตามแนวเส้นใย แล้ว layup จริงได้เท่าไร
ทำ: หาค่า modulus ของ structural battery electrolyte จากแหล่ง แล้วประเมิน modulus ขวางแนวเส้นใยและ layup แบบ quasi-isotropic ใน Code/03_Research/structural_battery_layup.py และ Doc/NOTE_STRUCTURAL_BATTERY_LAYUP_2026-12-14.md
ผล: อิเล็กโทรไลต์วัดได้ 412-540 MPa (อ่อนกว่า epoxy ราว 6 เท่า); layup ของรุ่น 2024 ได้ 29.2 GPa เทียบกับคาร์บอนไฟเบอร์ธรรมดา 54.0 GPa ค่าปรับจึงเป็น 1.85 ไม่ใช่ 0.71 ชิ้นส่วนจริงจึงขาดทุน 6.49 kg ไม่ใช่ประหยัด 3.67 kg; ตัวจำกัดไม่ใช่อิเล็กโทรไลต์ เพราะต่อให้ matrix แข็งถึง 10 GPa ก็ยังขาดทุน 3.3 kg ตัวจำกัดคือ modulus ตามแนวเส้นใยที่ 76 GPa เทียบกับ 135 GPa ของธรรมดา แปลว่าเส้นใยส่วนหนึ่งถูกใช้เป็นขั้วไฟฟ้าแทนที่จะรับแรง
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ตรวจวิธีกับคาร์บอนไฟเบอร์ธรรมดาได้ 54.0 GPa ตรงกับที่วงการอ้างราว 55 GPa [recall]
ถัดไป: ความแข็งแรงยังไม่ได้ตอบ อิเล็กโทรไลต์มีความแข็งแรงดึงแค่ 4.85 MPa ซึ่งน่าจะเป็นปัญหาหนักกว่าความแข็งเกร็ง

## 2026-12-14 — แก้: แบตเตอรี่เชิงโครงสร้างที่วัดได้จริงแข็งเกร็งพอแล้ว
ทำ: ตรวจค่า modulus 25 GPa ที่ยังเป็น [recall] จากแหล่ง แล้วคำนวณใหม่ทั้งแบบจำกัดด้วยความแข็งเกร็งและด้วยความแข็งแรง ใน Code/03_Research/structural_battery_corrected.py และ Doc/NOTE_STRUCTURAL_BATTERY_CORRECTED_2026-12-14.md
ผล: 25 GPa เป็นของรุ่น 2020/2021 (24 Wh/kg, >300 MPa) ส่วนรุ่น 2024 วัดได้ 30 Wh/kg ที่ modulus เกิน 76 GPa (ข่าวของ Chalmers ว่า 70 GPa) ค่าปรับด้านความแข็งเกร็งจึงเป็น 1.0 ไม่ใช่ 2.8 ข้อสรุป wave ก่อนที่ว่า "ไม่ประหยัดมวลเลย" จึงผิดและกลับด้าน ของจริงประหยัดได้ 1.09-1.79 kg ในตัวอย่าง 1000 Wh ที่มีโครงสร้าง 10 kg; ความเสี่ยงที่เหลือคือความแข็งแรง ซึ่งยังไม่มีค่าของรุ่น 2024 และต้องราว 600 MPa ถึงจะคุ้มในชิ้นส่วนที่จำกัดด้วยความแข็งแรง
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ใส่ 25 GPa กลับเข้าไปได้ -14.95 kg ตรงกับ wave ก่อนพอดี ยืนยันว่าตัวแปรเดียวที่เปลี่ยนคือ modulus ที่ยืนยันจากแหล่งแล้ว
ถัดไป: หาค่าความแข็งแรงของรุ่น 2024 และดูว่าค่า modulus ขวางแนวเส้นใยของ layup จริงเป็นเท่าไร

## 2026-12-14 — เมื่อไรแบตเตอรี่เชิงโครงสร้างถึงจะประหยัดมวลจริง
ทำ: ตรวจค่า dG และตัวเลข structural battery จากแหล่ง (ค้นเว็บ ไม่ดาวน์โหลด) แล้วคำนวณจุดคุ้มทุนของมวลรวม ใน Code/03_Research/structural_battery_breakeven.py และ Doc/NOTE_STRUCTURAL_BATTERY_BREAKEVEN_2026-12-14.md
ผล: ค่า LiF 587.7 และ BeO 580.1 ตรงกับตารางมาตรฐาน; Chalmers วัดได้ 30 Wh/kg (เดิม 24 เมื่อ 2021) ยืนยันคำว่า "ไม่กี่สิบ Wh/kg"; จุดสำคัญคือความแข็งเกร็ง ไม่ใช่ความจุ ของที่วัดได้จริง (30 Wh/kg ที่ 25 GPa) ไม่ประหยัดมวลที่อัตราส่วนใดเลย เพราะต้องใช้มวลเพิ่ม 2.8 เท่าเพื่อรับแรง ส่วน 525 Wh/kg ของหัวข้อก็ยังแพ้ในตัวอย่าง 10 kg โครงสร้าง (28.0 เทียบ 13.6 kg)
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; คำเดาของ AI เรื่องทิศทางของจุดคุ้มทุนผิดตอนร่างแรก แก้แล้วและบันทึกไว้
ถัดไป: ดูว่าค่า modulus 25 GPa ของตัวที่วัดได้จริงถูกต้องไหม (ยังเป็น [recall]) และทำไมวงการถึงไล่ตามความแข็งเกร็งมากกว่าความจุ

## 2026-12-13 — Where does 525 Wh/kg come from, and what is the chemical ceiling?
ทำ: คำนวณเพดาน Gibbs ต่อมวลสารตั้งต้นของ 6 คู่ปฏิกิริยา (Code/03_Research/chemical_energy_ceiling.py) ใน Doc/NOTE_CHEMICAL_ENERGY_CEILING_2026-12-13.md
ผล: graphite/LiCoO2 มีเพดาน 380 Wh/kg; เคมีทั้งหมดหยุดราว 6.4 kWh/kg (Be-O, Li-F); 525 Wh/kg มาจาก I_max x 1200 ไม่ใช่เคมี
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; 525 Wh/kg และเกณฑ์ 450 Wh/kg เป็น LEGACY_UNREVIEWED
ถัดไป: ตรวจค่า dG และตัวเลข structural battery จากแหล่ง; เปลี่ยนเกณฑ์เมื่อผู้เขียนเห็นด้วยเท่านั้น

## 2026-11-15 — Can the profile checker reject invalid inputs without overwriting evidence?
ทำ: เชื่อมตัวเปรียบเทียบ min/max กลางและตัวรันเดิม; เพิ่ม output isolation และเทส input/ขอบเขต/ผลลบ/CLI
ผล: 23 software tests ผ่าน; โปรไฟล์เดิมและ artifact เดิมไม่เปลี่ยน ไม่ใช่ simulation หรือ physical validation
ระดับ: ไม่เปลี่ยน claim; engine/research, source provenance และ physical units ยังไม่ครอบคลุม
ถัดไป: ต้องมี correspondence และเกณฑ์ของเส้นทางที่เหลือก่อนปิดความครอบคลุม Topic
commit: this commit

## Wave 1 (2026-07-30) - Standard Governance & Structural Rollout
- **Action:** Consolidated directory structure to 6x4 Grid standard.
- **Governance:** Deployed `VERIFICATION_SPEC.md`, `LIMITATIONS.md`, `FORMULA_AUDIT.md`, and `UPDATE_LOG.md`.
- **Claim Restraint:** Reframed status to `Tier D / Future Concept / Proposal Model`. Removed inflated status badges.
- **Controlling Blocker:** Requires empirical dataset ingestion in `Data/05_Simulation/` and standard verifier script execution.
