# Hardening Update Log: 0.31_SpaceTime_Propulsion

## 2026-12-13 — What can a gravity well give a spacecraft without propellant?
ทำ: งบพลังงานของ free fall, gravity assist และ Oberth ใน Code/03_Research/geodesic_energy_budget.py และ Doc/NOTE_GEODESIC_ENERGY_BUDGET_2026-12-13.md
ผล: บ่อที่ไม่เคลื่อนที่คืนความเร็วเท่าเดิม (5.000000 km/s); flyby หนึ่งครั้งให้ได้สูงสุดเท่าความเร็ววงโคจรที่ผิว (Jupiter 42.6 km/s); burn 1 km/s ที่ 3 R_sun ได้ 26.7 km/s
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; "fuel-less geodesic surfing" ใน README เป็น LEGACY_UNREVIEWED
ถัดไป: งบเต็มเส้นทาง Pluto-Sun พร้อม Jupiter flyby; ขีดจำกัดความร้อนที่ perihelion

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
