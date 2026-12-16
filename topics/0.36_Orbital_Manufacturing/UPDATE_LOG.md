# Hardening Update Log: 0.36_Orbital_Manufacturing

## 2026-12-15 — เติมเอกสารให้ครบ tier B ตามแบบของ 0.29 (checklist 6 ข้อที่ผู้เขียนเลือก)
ทำ: เพิ่มส่วน Research questions (AI ร่าง) และบรรทัด LEGACY ใน README; เขียน Doc/FIELD_MAP.md; เพิ่มส่วนที่ 3 ใน LIMITATIONS.md; เพิ่มส่วนแก้ไขใน Data/DATA_MANIFEST.md
ผล: ครบทั้ง 6 ข้อของ checklist; เพิ่มข้อความอย่างเดียว ไม่ได้ลบอะไร
ระดับ: งานเอกสาร ไม่ได้เปลี่ยน claim หรือระดับ L; tier ใน topic_readiness.json ยังไม่ได้แก้
ถัดไป: แก้ tier ใน topic_readiness.json หลังทำครบทุกหัวข้อ

## 2026-12-15 — บนพื้นโลกทำผลึกแบบไม่แตะผนังได้เท่าในวงโคจรไหม
ทำ: เทียบแรงดันจากน้ำหนักของเหลวที่ลดลงระหว่างที่ผลึกโต กับระดับแรงดันจากแรงตึงผิวที่พยุงช่องว่าง ใน Code/03_Research/ground_detached_pressure.py และ Doc/NOTE_GROUND_DETACHED_PRESSURE_2026-12-15.md
ผล: บนพื้นโลก แรงดันเปลี่ยนไป 2747 Pa ซึ่งเท่ากับ 4.6-23 % ของระดับแรงตึงผิว (ช่องว่าง 10-50 um) จึงควบคุมได้ด้วยการปรับแรงดันแก๊ส; NASA รายงานว่าผลึก Ge ที่ปลูกบนพื้นโลกแบบไม่แตะผนังมีตำหนิลดลงราว 100 เท่า มากเท่าหรือมากกว่าผลจากการบิน (ราว 10 เท่า)
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันตรงกับผล; ยังไม่รู้ว่าช่วงแรงดันที่ทำให้ของเหลวไม่แตะผนังได้อย่างเสถียรกว้างเท่าไร
ถัดไป: สำหรับวิธีนี้ วงโคจรช่วยแค่ทำให้ไม่ต้องควบคุมแรงดัน ไม่ได้ให้ผลึกที่บนพื้นโลกทำไม่ได้; ข้ออ้างเดิมว่าวงโคจรได้เปรียบเรื่องตำหนิจึงยังไม่มีหลักฐาน

## 2026-12-15 — ผลึกที่ปลูกในอวกาศดีขึ้นเพราะของเหลวนิ่ง หรือเพราะไม่แตะผนัง
ทำ: คำนวณการไหลจากแรงลอยตัวในของเหลวเจอร์เมเนียมขนาด 1 cm ที่ความเร่งต่างๆ แล้วเทียบแรงดันจากน้ำหนักของเหลวกับแรงดันจากแรงตึงผิว ใน Code/03_Research/microgravity_melt_convection.py และ Doc/NOTE_MICROGRAVITY_MELT_CONVECTION_2026-12-15.md
ผล: ที่ 1e-6 g ค่า Peclet ยังเป็น 9.1 การกระจายสารเจือจึงยังไม่ได้ถูกกำหนดด้วยการแพร่ล้วนๆ (ต้องลดเหลือ 1.1e-7 g หรือของเหลวเล็กกว่า 4.8 mm) และการสั่นของยาน (g-jitter) ทำให้การไหลกลับมาอีก; ที่เปลี่ยนชัดคือแรงดันจากน้ำหนักของเหลว ซึ่งลดจาก 2.75 kPa เหลือ 2.75 mPa ของเหลวจึงไม่ถูกกดติดผนัง ตรงกับข้อมูลการบินที่ผลึกไม่แตะผนังมีตำหนิลดลงมากที่สุด (75,000 เหลือ 800 ต่อ cm²)
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันตรงกับผล; ค่าวัสดุเป็น [recall]; ค่าในโปรไฟล์เดิม (45 ต่อ cm² และ 94 %) เป็น LEGACY_UNREVIEWED
ถัดไป: ข้อได้เปรียบของวงโคจรคือการไม่แตะผนัง แต่บนพื้นโลกก็ทำได้ถ้าควบคุมแรงดันแก๊ส ข้อได้เปรียบนี้จึงแคบกว่าที่โค้ดเดิมบอกไว้

## 2026-12-14 — Do the recalled values of the bonding-heat note hold against sources?
ทำ: ตรวจค่า [recall] ด้วยผลค้นหา (ไม่ดาวน์โหลด) แล้วเพิ่มตารางแหล่งอ้างอิงใน Doc/NOTE_DEPOSITION_HEAT_CRYO_POWER_2026-12-14.md
ผล: Si 4.63 eV และ C 7.37 eV ตรงกับแหล่ง; Bluefors XLDsl ทำได้ >30 µW ที่ 20 mK (ราว 8 µW ที่ 10 mK เป็นการอนุมานของ AI); เครื่องทำความเย็นที่ 4 K ได้ราว 1 % ของ Carnot (Radebaugh, NIST) ดังนั้นกำลังจริงคือ 140-220 kW ไปถึง 40 K และ 1-1.7 MW ไปถึง 300 K
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ข้อสรุปเดิมแข็งขึ้น
ถัดไป: กลับไปที่รายการหัวข้อ (0.27-0.39) แล้วเลือกตัวเลขหลักตัวถัดไปที่ยังไม่ได้ตรวจ

## 2026-12-14 — How much heat does laying atoms release, and what does a 10 mK stage need to remove it?
ทำ: งบความร้อนจากการยึดเกาะของอะตอมและงานของตู้เย็นแบบ Carnot ใน Code/03_Research/deposition_heat_cryo_power.py และ Doc/NOTE_DEPOSITION_HEAT_CRYO_POWER_2026-12-14.md
ผล: ที่อัตรา 3500 WPH พลังงานยึดเกาะปล่อยความร้อน 0.35 W (Si) ถึง 0.56 W (C) ที่ 10 mK มากกว่าที่ dilution stage ถอนได้ (~10 µW) 3.5e4-5.5e4 เท่า; งานขั้นต่ำแบบ Carnot ไปถึง 40 K คือ 1.4-2.2 kW และต้องใช้แผ่นระบายความร้อน 1e4 m²; ที่ 10 mK พิมพ์ได้เพียง ~3e-5 ของอัตรานั้น
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; 10 mK และ 3500 WPH เป็นค่าที่พิมพ์ใส่ (LEGACY_UNREVIEWED)
ถัดไป: ตรวจค่า [recall] (cohesive energy, กำลังของ dilution fridge, ประสิทธิภาพเทียบ Carnot) กับแหล่งอ้างอิง

## 2026-12-13 — How cold can a passive radiator at L2 get while rejecting a heat load?
ทำ: งบการแผ่รังสีความร้อนใน Code/03_Research/passive_radiator_floor.py และ Doc/NOTE_PASSIVE_RADIATOR_FLOOR_2026-12-13.md
ผล: ไม่มีพื้นผิวใดเย็นแบบ passive ได้ต่ำกว่า 2.725 K (CMB); ที่ 3 K การระบายความร้อน 1 W ต้องใช้แผ่นกว้าง 6.8e5 m² (ด้านละ 827 m); ที่ 40 K ใช้แค่ 6.9 m²; ฐาน 3 K ใน spec เป็นเป้าที่พิมพ์ใส่ (LEGACY_UNREVIEWED)
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct
ถัดไป: ประเมินความร้อนที่หัวพิมพ์ 1e6 หัวปล่อยออกมา และพลังงานที่ cryocooler ต้องใช้ในแต่ละขั้น

## 2026-12-13 — Can a million-nozzle atomic printer reach 3500 wafers per hour?
ทำ: นับอะตอมใน Code/03_Research/atomic_print_throughput.py และ Doc/NOTE_ATOMIC_PRINT_THROUGHPUT_2026-12-13.md
ผล: wafer 300 mm หนึ่งชั้นอะตอมมี 4.8e17 อะตอม; ถ้าจะได้ 3500 WPH แต่ละหัวต้องวาง 4.7e11 อะตอม/s และขยับปลายด้วยความเร็ว 687 m/s; ถ้าวางได้เท่าปลายเข็ม scanning probe (1-100 อะตอม/s) ชั้นเดียวใช้เวลา 150-15000 ปี
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; 3500 WPH เป็นเป้าที่พิมพ์ใส่ (LEGACY_UNREVIEWED)
ถัดไป: ตรวจว่าการทำความเย็นแบบ passive ที่จุด L2 ลงไปได้ต่ำแค่ไหน (spec เขียนไว้ 3 K) จากแหล่งอ้างอิง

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
