# 0.22 ชีวฟิสิกส์และต้นกำเนิดชีวิต (Biophysics Origin of Life)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน งานแรกตาม Standard v2: wave LT1 2026-11-30 (`C_SHARED_ASH`, L1) ดู [`Doc/PROPOSAL_SHARED_ASH_MIXTURE_2026-11-30.md`](Doc/PROPOSAL_SHARED_ASH_MIXTURE_2026-11-30.md)
> Waves 2026-11-30: SC1 (`C_L3_STORE_CLOSURE`, L1) ดู [`core/SYNTHESIS_AUDIT.md`](../../core/SYNTHESIS_AUDIT.md) 7.13 และ [`docs/meta/FIELD_MAPS_2026-11-30.md`](../../docs/meta/FIELD_MAPS_2026-11-30.md)
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

ชีวิตเกิดขึ้นและคงอยู่ได้อย่างไร ในฐานะโครงสร้างที่เผาพลังงานเพื่อคงอยู่และถูกคัดสรรด้วยการบริหารทรัพยากร

## ปัญหาจริงในวงการตอนนี้

dissipative structure (Prigogine), dissipative adaptation (England 2013), autocatalysis และการแข่งขันของ replicator ทางเคมี

(AI สรุปจากความรู้ทั่วไป ยังไม่ได้ทำ field map ตาม §16.1 ต้องตรวจแหล่งอ้างอิงก่อนใช้)

## คำอธิบายของผู้เขียน

ตรงกับแกนของผู้เขียนโดยตรง: ชั้น 3 การคัดสรรด้วยการบริหารทรัพยากร ไม่ใช่การเรียนรู้ (`core/AUTHOR_PROPOSITION.md` §1 ข้อ 1, 4, 5)

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** ตัวบ่งชี้แบบสังเคราะห์และแบบจำลองพับโปรตีน HP
- **ทำไมยังใช้ไม่ได้:** เป็นข้อมูลสังเคราะห์และ proxy
- **ดูงานเดิม:** [0.22_Biophysics_Origin_of_Life ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.22_Biophysics_Origin_of_Life) หรือ `git show archive/legacy-2026-11:topics/0.22_Biophysics_Origin_of_Life/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** `docs/data/external/biology/`, `ecology/tilman1977_chemostat`

## จุดเริ่มที่เสนอ (AI)

ดูงาน Q1 (R* กับ MaxEP) และ Q2 (replicator ทางเคมี ผู้เขียนหยุดไว้ 2026-11-28) ก่อนตั้งคำถามใหม่

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
