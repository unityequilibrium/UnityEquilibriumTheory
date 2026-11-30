# 0.12 พลังงานสุญญากาศและแรง Casimir (Vacuum Energy Casimir)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน งานแรกตาม Standard v2: wave VT1 2026-11-30 (`C_TRACE_IN_RADIATION`, L1) ดู [`Doc/LITERATURE_MAP_VACUUM_AND_TRACE_2026-11-30.md`](Doc/LITERATURE_MAP_VACUUM_AND_TRACE_2026-11-30.md)
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

ทำไมพลังงานของสุญญากาศเล็กมาก และ "จักรวาลไม่ว่างเพราะร่องรอยสะสม" ทำให้สุญญากาศขึ้นกับประวัติได้ไหม

## ปัญหาจริงในวงการตอนนี้

ปัญหาค่าคงที่ของจักรวาลต่างจากการคำนวณราว 120 อันดับ และ DESI DR2 ส่อว่าพลังงานมืดอาจเปลี่ยนตามเวลา ส่วนแรง Casimir วัดได้ตรงกับการคำนวณมาตรฐาน

(AI สรุปจากความรู้ทั่วไป ยังไม่ได้ทำ field map ตาม §16.1 ต้องตรวจแหล่งอ้างอิงก่อนใช้)

## คำอธิบายของผู้เขียน

ข้อ 9 ของผู้เขียน: จักรวาลไม่ว่างเพราะร่องรอยที่ถูก encode สะสมมา และผู้เขียนจะวิจัยต่อ (`core/AUTHOR_PROPOSITION.md` §1 และ §4)

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** benchmark แรง Casimir จากข้อมูล Mohideen/Roy
- **ทำไมยังใช้ไม่ได้:** ได้ค่าตามสูตรมาตรฐาน และ Λ ถูก anchor กับค่าที่วัดได้
- **ดูงานเดิม:** [0.12_Vacuum_Energy_Casimir ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.12_Vacuum_Energy_Casimir) หรือ `git show archive/legacy-2026-11:topics/0.12_Vacuum_Energy_Casimir/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** ข้อมูล Casimir อยู่ในงานเดิมใน tag
- **ข้อมูลที่คืนมา 2026-11-29:** 9 ไฟล์ใน `Data/` (**แก้ 2026-11-30:** เดิมเขียนว่าเป็นข้อมูลจริง แต่ยังไม่ได้ตรวจ บางไฟล์ไม่ใช่ข้อมูลจริง ดู `docs/meta/RESTORED_DATA_AUDIT_2026-11-30.md`; ไฟล์ข้อมูลและไฟล์อ้างอิงของงานเดิม ไม่รวมโค้ด ผลลัพธ์ของโมเดล และไฟล์ governance) ยังไม่ได้ตรวจกับแหล่งต้นทางและยังไม่ลงทะเบียนใน `docs/standard/data_manifest.json` ก่อนใช้ใน Test Card ต้องตรวจและลงทะเบียนตาม STANDARD §7

## จุดเริ่มที่เสนอ (AI)

candidate C ของการคัดกรอง: ความหนาแน่นพลังงานมืดตามพลังงานอิสระที่ถูกเผาสะสม เป็นข้อเดียวที่ ΛCDM ไม่มี ดูงานพลังงานมืดของ Card v2 ใน 0.3 ประกอบ

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
