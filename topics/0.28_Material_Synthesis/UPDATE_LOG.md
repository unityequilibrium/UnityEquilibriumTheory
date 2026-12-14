# Hardening Update Log: 0.28_Material_Synthesis

## 2026-12-13 — Can a 432 MHz sound wave lock bilayer graphene at the 1.1 degree magic angle?
ทำ: ตรวจสเกลความยาวและพลังงานใน Code/03_Research/acoustic_scale_check.py และ Doc/NOTE_ACOUSTIC_SCALE_CHECK_2026-12-13.md
ผล: ความยาวคลื่น 432 MHz คือ 48.6 um ยาวกว่าลาย moire 12.8 nm ราว 3800 เท่า (ต้องใช้ 1.64 THz); ที่ strain 1e-4 พลังงานต่ออะตอมเป็น 2.4e-6 ของ kT ที่ 1300 K
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; 432 MHz และ 1.1 องศาในโค้ดเดิมมาจากพารามิเตอร์ (LEGACY_UNREVIEWED)
ถัดไป: ตรวจค่าวัสดุและวิธี tear-and-stack จากแหล่งอ้างอิง; ดูว่า SAW ใช้กับ graphene ทำอะไรได้จริง

## 2026-11-15 — Can the profile checker reject invalid inputs without overwriting evidence?
ทำ: เชื่อมตัวเปรียบเทียบ min/max กลางและตัวรันเดิม; เพิ่ม output isolation และเทส input/ขอบเขต/ผลลบ/CLI
ผล: 23 software tests ผ่าน; โปรไฟล์เดิมและ artifact เดิมไม่เปลี่ยน ไม่ใช่ simulation หรือ physical validation
ระดับ: ไม่เปลี่ยน claim; engine/research, source provenance และ physical units ยังไม่ครอบคลุม; เอกสาร >=500 K กับ profile max_thermal_decay_k ยังตีความไม่ตรงกัน
ถัดไป: ต้องมี correspondence และเกณฑ์ของเส้นทางที่เหลือก่อนปิดความครอบคลุม Topic
commit: this commit

## Wave 1 (2026-07-30) - Standard Governance & Structural Rollout
- **Action:** Consolidated directory structure to 6x4 Grid standard.
- **Governance:** Deployed `VERIFICATION_SPEC.md`, `LIMITATIONS.md`, `FORMULA_AUDIT.md`, and `UPDATE_LOG.md`.
- **Claim Restraint:** Reframed status to `Tier D / Future Concept / Proposal Model`. Removed inflated status badges.
- **Controlling Blocker:** Requires empirical dataset ingestion in `Data/05_Simulation/` and standard verifier script execution.
