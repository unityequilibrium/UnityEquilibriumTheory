# Hardening Update Log: 0.31_SpaceTime_Propulsion

## 2026-12-15 — เติมเอกสารให้ครบ tier B ตามแบบของ 0.29 (checklist 6 ข้อที่ผู้เขียนเลือก)
ทำ: เพิ่มส่วน Research questions (AI ร่าง) และบรรทัด LEGACY ใน README; เขียน Doc/FIELD_MAP.md; เพิ่มส่วนที่ 3 ใน LIMITATIONS.md; เพิ่มส่วนแก้ไขใน Data/DATA_MANIFEST.md
ผล: ครบทั้ง 6 ข้อของ checklist; เพิ่มข้อความอย่างเดียว ไม่ได้ลบอะไร
ระดับ: งานเอกสาร ไม่ได้เปลี่ยน claim หรือระดับ L; tier ใน topic_readiness.json ยังไม่ได้แก้
ถัดไป: แก้ tier ใน topic_readiness.json หลังทำครบทุกหัวข้อ

## 2026-12-15 — โฉบผ่านดาวพฤหัสบดีอย่างเดียว เทียบกับพุ่งลงหาดวงอาทิตย์ โดยใช้ 1 km/s เท่ากัน
ทำ: ใช้วิธี patched conics คำนวณการโฉบผ่านดาวพฤหัสบดีหลังเดินทางจากโลกด้วยวงโคจรที่ใช้พลังงานน้อยที่สุด ใน Code/03_Research/jupiter_flyby_vs_dive.py และ Doc/NOTE_JUPITER_FLYBY_VS_DIVE_2026-12-15.md
ผล: ถ้าโฉบผ่านเฉยๆ ความเร็วยังไม่พอหนีดวงอาทิตย์ (18.39 เทียบกับ 18.46 km/s); ถ้าจุดเครื่องยนต์ 1 km/s ตอนเข้าใกล้ดาวพฤหัสบดีที่สุด จะออกไปด้วยความเร็ว 13.8-15.4 km/s ซึ่งมากกว่าการพุ่งลงหาดวงอาทิตย์ (11.0 km/s) โดยไม่ต้องมีแผ่นกันความร้อน และไม่ต้องตกลงไปนาน 2 ปี
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันผิดทั้งสองข้อ (คาดว่าโฉบผ่านเฉยๆ ได้ 6 km/s และการพุ่งลงหาดวงอาทิตย์จะชนะ)
ถัดไป: การพุ่งลงหาดวงอาทิตย์คุ้มค่าเฉพาะเมื่อเริ่มจากที่ไกลมาก เช่นวงโคจรของดาวพลูโต; ถ้าเริ่มจากดาวพฤหัสบดี การจุดเครื่องยนต์ตอนโฉบผ่านดาวพฤหัสบดีดีกว่า

## 2026-12-15 — ต้องเสียความเร็วเท่าไรจึงพุ่งลงไปถึง 7.2 R_sun ได้ และขาออกจะได้ความเร็วเท่าไร
ทำ: คำนวณวงโคจร Kepler จากวงโคจรของโลก ดาวพฤหัสบดี และดาวพลูโต ใน Code/03_Research/solar_dive_budget.py และ Doc/NOTE_SOLAR_DIVE_BUDGET_2026-12-15.md
ผล: ต้องหักความเร็วในแนวสัมผัสออก 22.2 / 11.6 / 4.55 km/s และใช้เวลาตกลงไป 0.19 / 2.1 / 44 ปี ตามลำดับ; จุดเครื่อง 1 km/s ที่ perihelion แล้ว ถ้าเริ่มจากโลกจะหลุดจากระบบสุริยะไม่ได้เลย เริ่มจากดาวพฤหัสบดีได้ 11.0 km/s เริ่มจากดาวพลูโตได้ 20.4 km/s
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้เรื่องความเร็วขาออกผิด (คิดว่าทุกจุดเริ่มจะได้เกือบ 21.5) บันทึกไว้ตรงๆ; ตัวเลขของ wave ก่อนใช้ได้เฉพาะเมื่อยานตกลงมาจากระยะอนันต์
ถัดไป: การโฉบผ่านดาวพฤหัสบดีช่วยหักความเร็วได้โดยไม่ใช้เชื้อเพลิง; ต้องเทียบความเร็ว 11 km/s ที่ได้ กับการโฉบผ่านดาวพฤหัสบดีอย่างเดียวโดยไม่ต้องพุ่งเข้าหาดวงอาทิตย์

## 2026-12-15 — การจุดเครื่องยนต์ใกล้ดวงอาทิตย์ (Oberth) ทำได้ใกล้แค่ไหนก่อนแผ่นกันความร้อนจะทนไม่ไหว
ทำ: คำนวณอุณหภูมิสมดุลการแผ่รังสีของแผ่นกันความร้อน โดยเทียบสัดส่วน alpha/epsilon จากจุดของ Parker Solar Probe ใน Code/03_Research/perihelion_heat_limit.py และ Doc/NOTE_PERIHELION_HEAT_LIMIT_2026-12-15.md
ผล: ที่ 3 R_sun ผิวแผ่นกันความร้อนจะร้อนถึง 2706 degC; ถ้าไม่ให้เกิน 1650 degC ที่แผ่นเคยผ่านการทดสอบ เข้าใกล้ได้สุดที่ 7.20 R_sun; การจุดเครื่อง 1 km/s ที่ระยะนั้นได้ความเร็ว 21.5 km/s ซึ่งเป็น 80% ของ 26.7 km/s ที่ได้ใน wave ก่อน
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันตรงกับผล; ระยะ 9.86 R_sun ของ Parker เป็น [recall]
ถัดไป: การจะเข้ามาถึง 7 R_sun ได้ต้องหักความเร็วในแนวสัมผัสวงโคจรออกก่อน (Parker ต้องใช้การโฉบผ่านดาวศุกร์ 7 ครั้ง) ยังไม่ได้คำนวณงบส่วนนี้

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
