# Hardening Update Log: 0.29_Ocean_Recovery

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
