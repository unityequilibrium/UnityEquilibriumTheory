# Hardening Update Log: 0.30_Mega_Flora_Biotech

## 2026-12-15 — เติมเอกสารให้ครบ tier B ตามแบบของ 0.29 (checklist 6 ข้อที่ผู้เขียนเลือก)
ทำ: เพิ่มส่วน Research questions (AI ร่าง) และบรรทัด LEGACY ใน README; เขียน Doc/FIELD_MAP.md; เพิ่มส่วนที่ 3 ใน LIMITATIONS.md; เพิ่มส่วนแก้ไขใน Data/DATA_MANIFEST.md
ผล: ครบทั้ง 6 ข้อของ checklist; เพิ่มข้อความอย่างเดียว ไม่ได้ลบอะไร
ระดับ: งานเอกสาร ไม่ได้เปลี่ยน claim หรือระดับ L; tier ใน topic_readiness.json ยังไม่ได้แก้
ถัดไป: แก้ tier ใน topic_readiness.json หลังทำครบทุกหัวข้อ

## 2026-12-15 — ต้องทดลองแบบไหนจึงจะรู้ว่าเสียงช่วยให้พืชโตจริงหรือไม่
ทำ: วิเคราะห์ว่าต้องใช้พืชกี่ต้นต่อกลุ่ม (power analysis) และโอกาสที่จะได้ผลบวกลวงเมื่อลองหลายความถี่ ใน Code/03_Research/sound_trial_power.py และ Doc/NOTE_SOUND_TRIAL_POWER_2026-12-15.md
ผล: ถ้าผลจริงคือ 10 % ต้องใช้ราว 100 ต้นต่อกลุ่ม (CV 25 %); ถ้าผลจริงคือ +57.5 % ตามโค้ดเดิม ใช้แค่ 3-4 ต้นต่อกลุ่มก็เห็นแล้ว; การลอง 10 ความถี่แล้วเลือกรายงานเฉพาะความถี่ที่ดีที่สุด มีโอกาสได้ผลบวกลวง 40 %; วงการยังไม่มีการวิเคราะห์รวมผลการทดลอง (meta-analysis) และงานส่วนใหญ่ไม่ได้รายงานค่าเสียงที่ใช้
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันตรงกับผล; ค่า CV เป็น [recall]
ถัดไป: ถ้าผล +57.5 % เป็นจริง การทดลองเล็กๆ ก็จะเห็นได้ง่าย สภาพของวงการตอนนี้จึงเข้ากับผลขนาดเล็กหรือไม่มีผลมากกว่า; การทดลองที่ตัดสินได้คือกำหนดความถี่เดียวไว้ล่วงหน้า ใช้พืชราว 100 ต้นต่อกลุ่ม และวัดผลแบบไม่รู้ว่าต้นไหนอยู่กลุ่มไหน

## 2026-12-15 — เสียงเป็นเชื้อเพลิงหรือเป็นสัญญาณให้พืช
ทำ: เทียบเส้นทางพลังงานกับเส้นทางสัญญาณ ใน Code/03_Research/sound_trigger_not_fuel.py และ Doc/NOTE_SOUND_TRIGGER_NOT_FUEL_2026-12-15.md
ผล: ถ้าจะให้เสียงเป็นแหล่งพลังงานของการโตเพิ่ม 57.5% ต้องเปิดเสียง 120.6 dB ทั้งวัน ซึ่งเกินระดับที่หูเจ็บปวด จึงตัดทิ้งได้; ถ้าเสียงเป็นสัญญาณ พืชยังมีช่องให้โตได้ถึง 4.6-6 เท่าของผลผลิตในแปลงปกติ ค่า 57.5% ใช้ช่องนั้นแค่ 11.5-16%
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ที่ AI คาดไว้ก่อนรันตรงกับผล; งานทบทวน 404 ชิ้นพบว่ารายงานขนาดของเสียงไม่ครบจนทำ meta-analysis ไม่ได้
ถัดไป: คำถามที่เหลือเป็นเรื่องการทดลอง ไม่ใช่เรื่องพลังงาน ต้องหางานทดลองที่มีกลุ่มควบคุมและทำซ้ำได้ ซึ่งไม่ได้ใช้เทคโนโลยีเชิงพาณิชย์

## 2026-12-13 — Where would 57.5 % faster plant growth get its energy, and can sound supply it?
ทำ: งบพลังงานใน Code/03_Research/growth_energy_budget.py และ Doc/NOTE_GROWTH_ENERGY_BUDGET_2026-12-13.md
ผล: 57.5 % ในโค้ดเดิมคืออัตราส่วนเพดานที่พิมพ์ใส่ (150/100); ถ้าเพิ่มจริงจะต้องเก็บพลังงานแสง 1.57 % (ยังต่ำกว่าเพดาน 4.6-6.0 %); เสียง 100 dB ให้พลังงานแค่ 0.87 % ของส่วนที่เพิ่ม
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; 57.5 % เป็น LEGACY_UNREVIEWED
ถัดไป: ตรวจค่าประสิทธิภาพและงานทดลองเรื่องเสียงกับพืชที่มีกลุ่มควบคุมจากแหล่งอ้างอิง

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
