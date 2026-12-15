# Hardening Update Log: 0.35_ICN_Digital_Automation

## 2026-12-15 — เติมเอกสารให้ครบ tier B ตามแบบของ 0.29 (checklist 6 ข้อที่ผู้เขียนเลือก)
ทำ: เพิ่มส่วน Research questions (AI ร่าง) และบรรทัด LEGACY ใน README; เขียน Doc/FIELD_MAP.md; เพิ่มส่วนที่ 3 ใน LIMITATIONS.md; เพิ่มส่วนแก้ไขใน Data/DATA_MANIFEST.md
ผล: ครบทั้ง 6 ข้อของ checklist; เพิ่มข้อความอย่างเดียว ไม่ได้ลบอะไร
ระดับ: งานเอกสาร ไม่ได้เปลี่ยน claim หรือระดับ L; tier ใน topic_readiness.json ยังไม่ได้แก้
ถัดไป: แก้ tier ใน topic_readiness.json หลังทำครบทุกหัวข้อ

## 2026-12-15 — ทำให้ผิวด้านหน้าร้อนพอจะไม่พองได้ไหม
ทำ: เทียบปริมาณไฮโดรเจนที่ฝังตลอดเส้นทางกับเกณฑ์การพองของทังสเตนที่วัดได้ แล้วคำนวณอุณหภูมิสมดุลการแผ่รังสีของผิว ใน Code/03_Research/front_blister_temperature.py และ Doc/NOTE_FRONT_BLISTER_TEMPERATURE_2026-12-15.md
ผล: แก๊สที่ชนทำให้ผิวร้อนขึ้นแค่ 10.9 mW/m² ผิวจึงอยู่ที่ 21-28 K; ปริมาณที่ฝังตลอดเส้นทาง 2e18 อยู่ในช่วงเกณฑ์ที่วัดได้ (2e17 ถึง 1e20) และเกินเกณฑ์ที่เริ่มเกิดฟองแก๊ส; ถ้าจะให้ผิวร้อนถึง 800 K ซึ่งเป็นอุณหภูมิที่ไม่เกิดการพอง ต้องใช้กำลัง 7-21 kW ต่อ m²
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันตรงกับผล; ยังไม่มีข้อมูลของ graphite, beryllium และ SiC
ถัดไป: การทำให้ผิวร้อนใช้ไม่ได้จริง ทางที่เหลือคือชั้นนอกที่ยอมให้หลุดลอกได้ ผิวที่มีรูพรุนให้ไฮโดรเจนหนีออกได้ หรือวัสดุที่มีเกณฑ์การพองสูงกว่านี้

## 2026-12-15 — ตลอดเส้นทางไป alpha Centauri ที่ 0.01 c ผิวด้านหน้าของยานจะสึกไปเท่าไร
ทำ: ย่อผลของ Hoang และคณะ (2017) จาก 0.2 c ลงมาที่ 0.01 c ใน Code/03_Research/trip_erosion_at_001c.py และ Doc/NOTE_TRIP_EROSION_AT_001C_2026-12-15.md
ผล: ฝุ่นทำให้ผิวสึกตลอดเส้นทาง 8-167 um (ถ้าคิดว่าความเสียหายแปรตามพลังงาน v² หรือตามโมเมนตัม v) ซึ่งน้อยกว่าระยะห่างระหว่างแผ่นกันชน 5 cm ถึง 1 m ที่ได้ใน wave ก่อนมาก; โปรตอนที่ความเร็วนี้มีพลังงาน 47 keV และฝังอยู่ในผิว ปริมาณตลอดเส้นทาง 2e18 ต่อ cm² เกินเกณฑ์ที่ผิวจะพองและหลุดลอก 2-20 เท่า
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันตรงกับผล; เกณฑ์การพองของผิวเป็น [recall]
ถัดไป: ความเสียหายหลักของผิวด้านหน้าคือการพองจากไฮโดรเจน ไม่ใช่การสึก; ต้องหาข้อมูลเกณฑ์การพองของวัสดุที่จะใช้จริง

## 2026-12-14 — How far apart must the sheets of a Whipple-type front be at 0.01 c?
ทำ: ใช้การอนุรักษ์โมเมนตัมและพลังงานคำนวณกลุ่มพลาสมาที่เกิดหลังชนแผ่นแรก ใน Code/03_Research/whipple_spacing_at_001c.py และ Doc/NOTE_WHIPPLE_SPACING_AT_001C_2026-12-14.md
ผล: อะตอมคาร์บอนแต่ละตัวมีพลังงาน 560 keV จึงกลายเป็นพลาสมาทั้งหมด; กลุ่มพลาสมาขยายเป็นกรวยราว 45° เหมือนที่ 7 km/s; ถ้ายอมให้ผนังหลังระเหิดไม่เกิน 1 mm ต่อครั้ง ฝุ่น 1e-3 g ต้องเว้นช่องห่าง 5-10 cm และฝุ่น 0.1 g ต้องเว้น 0.5-1 m
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ยังไม่มีผลทดลองที่ 3000 km/s ไว้เทียบ
ถัดไป: ส่วนของพลังงานที่กลายเป็นรังสี X และการชนซ้ำที่จุดเดิม; หรือกลับไปตรวจค่าในหัวข้ออื่น

## 2026-12-14 — How thick a front shield does a 0.01 c pod burn through per AU of dust?
ทำ: อินทิเกรต flux ของ Grün 1985 เป็นความหนาแน่นมวลฝุ่น แล้วทำงบพลังงานการระเหิดใน Code/03_Research/shield_erosion_per_au.py และ Doc/NOTE_SHIELD_EROSION_PER_AU_2026-12-14.md
ผล: ฝุ่นหนาแน่น 9.5e-20 kg/m³ (ตรงกับค่าเมฆ zodiacal ~1e-19 [recall]); ทุก 1 AU ฝุ่นชนแผ่นด้านหน้า 14 µg/m² พาพลังงาน 6.4e4 J และกัดกร่อน graphite ราว 0.5 µm; เดินทางไปถึง Pluto กร่อนแค่ราว 20 µm; อันตรายจริงอยู่ที่เม็ดฝุ่นใหญ่ซึ่งเจอไม่บ่อย (≥1e-3 g ราว 1 ครั้งต่อ 170 AU ต่อ pod)
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ทางพลังงานนี้ใช้ประมาณได้แค่ระดับขนาด (order of magnitude)
ถัดไป: แผ่นกันแบบ Whipple ที่ 3000 km/s ต้องเว้นระยะระหว่างแผ่นเท่าไร (กลุ่มไอขยายตัวเร็วแค่ไหน)

## 2026-12-14 — What does dust do to a pod at 0.01 c, and how far ahead must it see?
ทำ: งบพลังงานการชนฝุ่นและระยะเบรกใน Code/03_Research/dust_hits_and_stopping.py และ Doc/NOTE_DUST_HITS_AND_STOPPING_2026-12-14.md (flux ฝุ่นจากแบบจำลอง Grün 1985 ตามหน้า SPENVIS)
ผล: ที่ 0.01 c ฝุ่น 1 กรัมชนด้วยพลังงาน 4.5 GJ; ทุก 1 AU ด้านหน้าขนาด 10 m² โดนฝุ่น ≥1e-6 g ราว 14 ครั้ง ครั้งละเท่า TNT 1 กรัม; ระยะเบรกคือ 3.1 AU ที่ 1 g และ 0.31 AU ที่ 10 g; ใน 1 ms pod เคลื่อนที่ไป 3 km
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; การหลบหลีกต้องใช้ช่องทางที่กำหนดไว้ก่อนปล่อย ไม่ใช่การตอบสนองบนยาน (AI อนุมาน)
ถัดไป: หาความหนาของ shield ที่ต้องใช้ต่อ AU จากงาน Starshot / Whipple shield

## 2026-12-13 — Can one controller steer pods across the solar system with 5-15 ms latency?
ทำ: งบเวลาที่สัญญาณใช้เดินทางใน Code/03_Research/light_time_control.py และ Doc/NOTE_LIGHT_TIME_CONTROL_2026-12-13.md
ผล: แสงไปถึงดวงจันทร์ใน 1.28 s, ดาวอังคาร 4.4-21.0 นาที, ดาวพฤหัส 35-52 นาที; ระหว่างส่งคำสั่งไปกลับหนึ่งรอบถึงดาวอังคาร pod ที่วิ่ง 0.01 c เคลื่อนไปได้ 1.6-7.6 ล้าน km; ที่ 0.01 c พลังงานจลน์เท่ากับระเบิด 1.1 kt TNT ต่อมวล 1 kg
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; latency และสถานะ "uninterrupted" ในโค้ดเดิมพิมพ์ใส่ (LEGACY_UNREVIEWED)
ถัดไป: ระยะห่างที่ pod ต้องเว้นไว้ถ้านำทางเอง และความเสี่ยงชนฝุ่นที่ 0.01 c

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
