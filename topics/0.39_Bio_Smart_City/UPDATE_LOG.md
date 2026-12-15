# Hardening Update Log: 0.39_Bio_Smart_City

## 2026-12-15 — ใช้อัตราตายของต้นไม้ที่โตเต็มที่แล้ว ไม่ใช่ของต้นที่เพิ่งปลูก
ทำ: ใช้แบบจำลองเดิมกับอัตราตาย 1-3% ต่อปี (ต้นไม้เรือนยอดในป่า) และ 1.4% (ต้นไม้ในเมืองที่แข็งแรง ที่ Syracuse) ใน Code/03_Research/living_column_mature_mortality.py และ Doc/NOTE_LIVING_COLUMN_MATURE_MORTALITY_2026-12-15.md
ผล: ที่อัตราตาย 1-1.4% โอกาสที่ต้นหนึ่งจะตายถึงครึ่งเมื่อผ่านไป 49-69 ปี การเพิ่มเสาจึงกลับมาช่วยได้: เสา 16 ต้นทำให้โอกาสพังต่อช่วงรอ 21 ปีต่ำกว่า 1%; ถ้าต้นใหม่โตทันใน 8 ปี ใช้เสา 8 ต้นก็พอ; แต่ที่อัตราตาย 3% การเพิ่มเสาแทบไม่ช่วย
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันถูกแค่ปลายบน (ต้องใช้เสา 16 ต้น ไม่ใช่ 8)
ถัดไป: คำตอบขึ้นกับว่าต้นไม้ที่เป็นเสาจะตายในอัตราเท่าไรจริงๆ ซึ่งขึ้นกับชนิดต้นไม้ สถานที่ และการดูแล ข้อมูลของวงการที่มีตอนนี้ยังตอบไม่ได้

## 2026-12-15 — เสาที่เป็นต้นไม้ก็ตายได้เหมือนต้นไม้ ต้องมีกี่ต้นพื้นจึงไม่ถล่ม
ทำ: ใช้แบบจำลองทวินาม (binomial) กับอัตราตายของต้นไม้ริมถนนที่วัดได้ (3.5-5.1% ต่อปี) ใน Code/03_Research/living_column_mortality.py และ Doc/NOTE_LIVING_COLUMN_MORTALITY_2026-12-15.md
ผล: ต้นไม้ต้นเดียวมีโอกาสรอด 50 ปีแค่ 7-17%; ถ้าต้องใช้เวลา 21 ปีกว่าต้นใหม่จะโตมาแทน ยิ่งมีเสามาก ยิ่งพังแน่นอนขึ้น (เสา 4 ต้นพังได้ 35-59% เสา 24 ต้นพังได้ 53-93%) เพราะโอกาสที่ต้นหนึ่งจะตายภายในช่วงนั้นเกินครึ่ง; ถ้าต้นใหม่โตทันใน 8 ปี การเพิ่มเสาจะช่วยได้
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันผิด (คิดว่าเพิ่มเสาเป็น 8-12 ต้นจะช่วยได้) บันทึกไว้ตรงๆ
ถัดไป: สิ่งที่ต้องทำได้คือให้ต้นใหม่โตมาแทนได้ภายในราว 13 ปี หรือมีเสาที่ไม่ใช่ต้นไม้รองรับไว้ระหว่างที่รอ; ต้องหาอัตราตายของต้นไม้ที่โตเต็มที่แล้ว ไม่ใช่ของต้นที่เพิ่งปลูก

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
