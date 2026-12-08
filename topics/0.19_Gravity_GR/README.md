# 0.19 แรงโน้มถ่วงและสัมพัทธภาพทั่วไป (Gravity GR)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน งานตาม Standard v2 เริ่ม 2026-11-30
> Waves 2026-11-30: KV1 (`C_HORIZON_LEDGER_SCALAR`, L1) ดู [`core/SYNTHESIS_AUDIT.md`](../../core/SYNTHESIS_AUDIT.md) 7.13 และ [`docs/meta/FIELD_MAPS_2026-11-30.md`](../../docs/meta/FIELD_MAPS_2026-11-30.md)
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

แรงโน้มถ่วงและ GR ได้มาจาก UET อย่างไร และ UET ต่างจาก GR ตรงไหนที่วัดได้

## ปัญหาจริงในวงการตอนนี้

GR ผ่านทุกการทดสอบจนถึงตอนนี้ ค่า G ที่วัดในห้องทดลองยังกระจายกันมากกว่าความคลาดเคลื่อนที่แต่ละกลุ่มรายงาน

(AI สรุปจากความรู้ทั่วไป ยังไม่ได้ทำ field map ตาม §16.1 ต้องตรวจแหล่งอ้างอิงก่อนใช้)

## คำอธิบายของผู้เขียน

ภาพของผู้เขียนเรื่องการตกอิสระและ space สองแบบ (`core/AUTHOR_PROPOSITION.md` §4)

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** ตรวจค่า G กับ CODATA
- **ทำไมยังใช้ไม่ได้:** เป็นการเทียบค่าคงที่ ไม่ได้ derive GR
- **ดูงานเดิม:** [0.19_Gravity_GR ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.19_Gravity_GR) หรือ `git show archive/legacy-2026-11:topics/0.19_Gravity_GR/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** `docs/data/external/gravity/` (binary_pulsar_def, gpb, llr_equivalence, microscope, yukawa_fifth_force ฯลฯ)
- **ข้อมูลที่คืนมา 2026-11-29:** 4 ไฟล์ใน `Data/` (**แก้ 2026-11-30:** เดิมเขียนว่าเป็นข้อมูลจริง แต่ยังไม่ได้ตรวจ บางไฟล์ไม่ใช่ข้อมูลจริง ดู `docs/meta/RESTORED_DATA_AUDIT_2026-11-30.md`; ไฟล์ข้อมูลและไฟล์อ้างอิงของงานเดิม ไม่รวมโค้ด ผลลัพธ์ของโมเดล และไฟล์ governance) ยังไม่ได้ตรวจกับแหล่งต้นทางและยังไม่ลงทะเบียนใน `docs/standard/data_manifest.json` ก่อนใช้ใน Test Card ต้องตรวจและลงทะเบียนตาม STANDARD §7

## จุดเริ่มที่เสนอ (AI)

งานหลักของหัวข้อนี้ย้ายไปอยู่ใน core แล้ว: T001, T005, T031, T032 และ Card v1/v2 ใช้หัวข้อนี้รวมคำถามที่ยังเปิด

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
