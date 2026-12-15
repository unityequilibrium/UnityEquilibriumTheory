# Hardening Update Log: 0.34_Information_Centric_Nanofabrication

## 2026-12-15 — เติมเอกสารให้ครบ tier B ตามแบบของ 0.29 (checklist 6 ข้อที่ผู้เขียนเลือก)
ทำ: เพิ่มส่วน Research questions (AI ร่าง) และบรรทัด LEGACY ใน README; เขียน Doc/FIELD_MAP.md; เพิ่มส่วนที่ 3 ใน LIMITATIONS.md; เพิ่มส่วนแก้ไขใน Data/DATA_MANIFEST.md
ผล: ครบทั้ง 6 ข้อของ checklist; เพิ่มข้อความอย่างเดียว ไม่ได้ลบอะไร
ระดับ: งานเอกสาร ไม่ได้เปลี่ยน claim หรือระดับ L; tier ใน topic_readiness.json ยังไม่ได้แก้
ถัดไป: แก้ tier ใน topic_readiness.json หลังทำครบทุกหัวข้อ

## 2026-12-15 — การเขียนลวดลายบนซิลิกอนด้วยการดึงไฮโดรเจนออก (HDL) เร็วกว่าการย้ายอะตอมทีละตัวแค่ไหน
ทำ: ใช้ความเร็วเขียนเส้น 20 nm/s ของ Zyvex และกำหนดความกว้างเส้น 2-5 nm เอง ใน Code/03_Research/hdl_throughput.py และ Doc/NOTE_HDL_THROUGHPUT_2026-12-15.md
ผล: เขียนได้ 272-680 ตำแหน่งต่อวินาที เร็วกว่าการย้ายอะตอมใน wave ก่อน 245-1530 เท่า; พื้นที่ 1 um² ใช้เวลา 3-7 ชั่วโมง พื้นที่ 1 mm² ใช้เวลา 317-792 ปีต่อเข็ม; โหมดที่แก้ไขได้แม่นระดับอะตอมทำได้แค่ 0.1 ตำแหน่งต่อวินาที ความเร็วกับความแม่นยำจึงต้องแลกกัน
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันตรงกับผล; ความกว้างเส้นเป็นค่าที่ AI เลือก
ถัดไป: คำถามเรื่องความเร็วการผลิตของ 0.34 ได้คำตอบแล้ว: วิธีใช้เข็มเหมาะกับอุปกรณ์ควอนตัมและงานต้นแบบ ไม่เหมาะกับการผลิตจำนวนมาก

## 2026-12-15 — ใช้เข็มกล้องจุลทรรศน์ (scanning probe) วางอะตอมทีละตัว ต้องใช้เวลาเท่าไร
ทำ: ใช้อัตราจากหน่วยความจำอะตอมขนาด 1 kilobyte (Kalff 2016: 8000 bit ในเวลา "ไม่กี่ชั่วโมง" ซึ่งเท่ากับ 0.44-1.1 อะตอมต่อวินาทีต่อเข็ม) ใน Code/03_Research/probe_placement_time.py และ Doc/NOTE_PROBE_PLACEMENT_TIME_2026-12-15.md
ผล: วางอะตอมหนึ่งตัวต่อทรานซิสเตอร์หนึ่งตัว (1e10 ตำแหน่ง) ใช้เข็มเดียว 285-713 ปี หรือใช้เข็มเท่าจำนวนนั้นทำงานพร้อมกันหนึ่งปี; ซิลิกอนชั้นเดียวบนพื้นที่ 1 mm² ใช้เวลา 2-5e5 ปี; ซิลิกอน 1 mg ใช้เวลา 6e11-1.5e12 ปี ซึ่งนานกว่าอายุจักรวาล
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันตรงกับผลเป็นส่วนใหญ่; การตีความ "ไม่กี่ชั่วโมง" เป็น 2-5 ชั่วโมงเป็นค่าที่ AI เลือก
ถัดไป: วิธีนี้ใช้ได้กับงานต้นแบบและอุปกรณ์ควอนตัม ไม่ใช่การผลิตวัสดุจำนวนมาก; ต้องหาอัตราจริงของ hydrogen depassivation lithography บนซิลิกอน

## 2026-12-13 — Can a 5 GHz surface-acoustic standing wave hold one silicon atom to 0.1 nm?
ทำ: ตรวจความลึกและความแคบของบ่อดักใน Code/03_Research/saw_trap_precision.py และ Doc/NOTE_SAW_TRAP_PRECISION_2026-12-13.md
ผล: node ห่างกัน 390 nm; บ่อ Kapitza ลึกได้ไม่เกิน 7.2e-7 eV (2.8e-5 ของ kT) ทำให้อะตอมกระจายไป 17 um; ถ้าจะคุมให้อยู่ใน 0.1 nm ต้องใช้บ่อลึก 2.0e4 eV
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ค่า pm ในโค้ดเดิมเป็นระยะที่ node เลื่อน ไม่ใช่ตำแหน่งของอะตอม (LEGACY_UNREVIEWED)
ถัดไป: ตรวจอัตราการวางอะตอมด้วยปลายเข็ม (scanning probe) และเวลาที่ต้องใช้ทำชิปทั้งตัว

## 2026-11-15 — Is the current profile checker covered without claiming a physical simulation?
ทำ: ใช้ตัวเปรียบเทียบกลางและ 23 software regression cases พร้อม output isolation, input rejection และ CLI ผลลบ
ผล: 23/23 ผ่าน; โปรไฟล์และ artifact เก่าไม่เปลี่ยน เป็นเพียงการเทียบค่าที่ให้มากับ min/max
ระดับ: ไม่เปลี่ยน claim หรือสถานะฟิสิกส์; เส้นทาง engine/research และ physical correspondence ยังไม่ครอบคลุม
ถัดไป: ตรวจข้อกำหนดและ ownership ของเส้นทางอื่นโดยไม่ใช้ profile PASS รับรองแทน
commit: this commit

## Wave 1 (2026-07-30) - Standard Governance & Structural Rollout
- **Action:** Consolidated directory structure to 6x4 Grid standard.
- **Governance:** Deployed `VERIFICATION_SPEC.md`, `LIMITATIONS.md`, `FORMULA_AUDIT.md`, and `UPDATE_LOG.md`.
- **Claim Restraint:** Reframed status to `Tier D / Future Concept / Proposal Model`. Removed inflated status badges.
- **Controlling Blocker:** Requires empirical dataset ingestion in `Data/05_Simulation/` and standard verifier script execution.
