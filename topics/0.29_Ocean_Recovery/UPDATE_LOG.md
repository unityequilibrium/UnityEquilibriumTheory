# Hardening Update Log: 0.29_Ocean_Recovery

## 2026-12-15 — แดดที่ผ้าบังไว้ไปอยู่ที่ไหน ผ้าสะท้อนแสงกับผ้าสีเข้ม ลอยบนน้ำกับยกสูง
ทำ: งบพลังงานของแผ่นผ้าบาง ใน Code/03_Research/reef_shade_cloth_heat_path.py และ Doc/NOTE_REEF_SHADE_CLOTH_HEAT_PATH_2026-12-15.md
ผล: ผ้าที่ลอยบนน้ำส่งความร้อนที่ดูดไว้ลงน้ำ 97%; ผ้าดำลอยน้ำบังแสง 80% แต่เอาความร้อนออกได้แค่ 7% (0.14 K); ผ้าลอยน้ำต้องสะท้อนแสงอย่างน้อย 0.51 จึงจะได้ 1 K; ผ้าที่ยกสูงจากน้ำใช้ได้ทุกสี (ส่งลงน้ำแค่ 19%)
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันตรงกับผล; สัมประสิทธิ์การถ่ายเทความร้อนเป็น [recall]
ถัดไป: ผ้าที่ลอยบนน้ำปิดการระเหยซึ่งเป็นทางคายความร้อนหลักของผิวทะเล ทำให้น้ำอุ่นขึ้น ต้องหาว่าผ้าตาข่ายปล่อยไอน้ำผ่านได้แค่ไหน

## 2026-12-15 — การบังแดดทำให้ปะการังขาดแสงก่อนจะทำให้น้ำเย็นลงหรือไม่
ทำ: งบแสงแบบ Lambert-Beer ที่ความลึก 2 m เทียบกับงบความร้อนของ wave ก่อน ใน Code/03_Research/reef_shade_light_window.py และ Doc/NOTE_REEF_SHADE_LIGHT_WINDOW_2026-12-15.md
ผล: ที่ 2 m ปะการังได้แสงมากเกินพอ แสงจะเริ่มไม่พอ (6 mol/m²/วัน) เมื่อบังแดดเกิน 84% แต่การลดอุณหภูมิ 1 K ที่เวลาคงอยู่ 22 ชม. ต้องบังแดดแค่ 52%; ช่วง 76-84% ยังกดแสงตอนเที่ยงลงต่ำกว่า 394 umol/m²/s ซึ่งช่วยลดความเสียหายต่อสาหร่ายอีกทางหนึ่ง; ที่สันแนวปะการังซึ่งน้ำเปลี่ยนเร็ว ไม่มีช่วงไหนใช้ได้
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ความกังวลใน log ก่อนไม่เป็นจริงที่ 2 m ส่วนที่ AI คาดไว้ก่อนรันตรงกับผล; แสงผิวน้ำและ Kd ยังเป็น [recall]
ถัดไป: ผ้าบังแดดต้องสะท้อนแสง (ถ้าเป็นผ้าสีเข้ม ความร้อนยังลงน้ำ) และยังไม่ได้นับผลของการบังแดดนานหลายสัปดาห์ หัวข้อ 0.29 ด้านความเย็นตอบได้แล้ว: บังแดด 52-84% ในลากูนหรือแนวปะการังที่น้ำคงอยู่ราวหนึ่งวันขึ้นไป

## 2026-12-14 — น้ำขึ้นลงพัดความเย็นออกไปไหม คำนวณกับแนวปะการังจริง
ทำ: คำนวณอุณหภูมิที่ลดได้ในสภาวะคงตัวเมื่อน้ำถูกแลกเปลี่ยนด้วยน้ำขึ้นลง ใน Code/03_Research/reef_cooling_residence.py และ Doc/NOTE_REEF_COOLING_RESIDENCE_2026-12-14.md
ผล: ด้วยเวลาคงอยู่ของน้ำจริง (Dongsha 3.6-8.6 ชม., Lizard Island 22 ชม. ตอนฟอกขาวปี 2016) ที่ความลึก 2 m การแผ่รังสีอย่างเดียวลดได้ 0.16-0.97 K ซึ่งไม่ถึง 1 degC ที่สำคัญต่อการฟอกขาว; แต่การบังแดดซึ่งแนวคิดเดิมไม่ได้นับ ให้ผลเป็นสองเท่า และรวมกันได้ 0.55-3.37 K; เวลาคงอยู่ของน้ำเป็นตัวตัดสินว่าทำได้ที่ไหน
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ใส่เพดานการแลกเปลี่ยนความร้อนกับอากาศแล้ว (รันแรกให้ 10.6 K ที่เวลาคงอยู่ 10 วัน ซึ่งมากเกินจริง)
ถัดไป: ข้อจำกัดที่แท้จริงไม่ใช่ความร้อน ปะการังต้องการแสงเพื่อให้สาหร่ายอยู่ร่วมสังเคราะห์แสง การบังแดดหลายสัปดาห์จึงแลกความเครียดจากความร้อนเป็นการอดอาหาร ต้องหาแหล่งอ้างอิงเรื่องนี้ก่อนไปต่อ

## 2026-12-13 — Can passive radiative cooling lower a sea zone by 12 degC?
ทำ: งบพลังงานของการทำความเย็นด้วยการแผ่รังสีใน Code/03_Research/radiative_cooling_budget.py และ Doc/NOTE_RADIATIVE_COOLING_BUDGET_2026-12-13.md
ผล: เพดานในช่อง 8-13 um คือ 148 W/m² ที่ 300 K; ที่ 100 W/m² ลดได้ 2.5-5.0 K ในสภาวะคงตัว; ค่า 12 K ในโค้ดเดิมถูกพิมพ์ใส่ (0.8 K/h ซึ่งเท่ากับน้ำลึกแค่ 11 cm)
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; 12 degC เป็น LEGACY_UNREVIEWED
ถัดไป: ตรวจ lam และค่าการทำความเย็นจากแหล่งอ้างอิง; ลองคำนวณกับแนวปะการังจริง (พื้นที่ ความลึก น้ำขึ้นลง)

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
