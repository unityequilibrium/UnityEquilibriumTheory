# Hardening Update Log: 0.39_Bio_Smart_City

## 2026-12-13 — How thick must living tree trunks be to carry the second floor of a house?
ทำ: คำนวณขนาดเสาจากแรงกดและการโก่งเดาะ (Euler) ใน Code/03_Research/living_column_sizing.py และ Doc/NOTE_LIVING_COLUMN_SIZING_2026-12-13.md
ผล: พื้น 100 m² รับน้ำหนัก 4.5 kPa ใช้ safety factor 3 และเสา 4 ต้น แต่ละต้นรับ 338 kN; ต้องใช้ลำต้นหนา 16.7-20.7 cm ซึ่งต้นไม้โตถึงขนาดนี้ในราว 8-21 ปี; ในเชิงกลศาสตร์ทำได้
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ค่าวัสดุเป็น [recall]; ขนาดบ้านและ safety factor เป็นค่าที่ AI เลือก
ถัดไป: อ่านงาน Baubotanik และสะพานรากไม้มีชีวิต; ปัญหาที่เหลือคือข้อต่อที่ต้องรับการเคลื่อนไหวของต้นไม้ ปลวก และรากกับท่อ

## 2026-11-15 — Is the current profile checker covered without claiming a physical simulation?
ทำ: ใช้ตัวเปรียบเทียบกลางและ 23 software regression cases พร้อม output isolation, input rejection และ CLI ผลลบ
ผล: 23/23 ผ่าน; โปรไฟล์และ artifact เก่าไม่เปลี่ยน เป็นเพียงการเทียบค่าที่ให้มากับ min/max
ระดับ: ไม่เปลี่ยน claim หรือสถานะฟิสิกส์; ครอบคลุม Code ปัจจุบันที่มีเพียง checker นี้ โค้ดเพิ่มจะเปิด coverage gap ใหม่
ถัดไป: ต้องมีแบบจำลองและข้อมูลอิสระก่อนตรวจข้ออ้างวิศวกรรม ไม่ใช่เติมผลจากโปรไฟล์เอง
commit: this commit

## Wave 1 (2026-07-30) - Standard Governance & Structural Rollout
- **Action:** Consolidated directory structure to 6x4 Grid standard.
- **Governance:** Deployed `VERIFICATION_SPEC.md`, `LIMITATIONS.md`, `FORMULA_AUDIT.md`, and `UPDATE_LOG.md`.
- **Claim Restraint:** Reframed status to `Tier D / Future Concept / Proposal Model`. Removed inflated status badges.
- **Controlling Blocker:** Requires empirical dataset ingestion in `Data/05_Simulation/` and standard verifier script execution.
