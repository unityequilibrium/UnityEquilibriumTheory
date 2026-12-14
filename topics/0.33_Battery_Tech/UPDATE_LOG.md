# Hardening Update Log: 0.33_Battery_Tech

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
