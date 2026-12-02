# 0.17 ที่มาของมวล (Mass Generation)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน ยังไม่มีงานตาม Standard v2 ไม่มี claim
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

มวลของอนุภาคมาจากไหน และรูปแบบของมวล (เช่นความสัมพันธ์ Koide) มีเหตุผลตาม UET ไหม

## ปัญหาจริงในวงการตอนนี้

Higgs ให้มวลผ่าน Yukawa แต่ค่า Yukawa และลำดับขั้นของมวลยังไม่มีคำอธิบาย ความสัมพันธ์ Koide ยังเป็นแค่ตัวเลขที่ตรง

(AI สรุปจากความรู้ทั่วไป ยังไม่ได้ทำ field map ตาม §16.1 ต้องตรวจแหล่งอ้างอิงก่อนใช้)

## คำอธิบายของผู้เขียน

ภาพเดิมของหัวข้อ (มกราคม 2026): มวลเกิดจากการแตกสมมาตรของ V(C) ดู `git show 341fc2650:research_uet/topics/0.17_Mass_Generation/README.md` ถ้อยคำในหน้านั้น AI ช่วยเขียน ใช้เป็นเจตนาของโจทย์ได้ ส่วนตัวเลขและคำอ้างเป็น `LEGACY_UNREVIEWED`

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** ตรวจ Higgs coupling เทียบ κ = 1 และสูตร Koide
- **ทำไมยังใช้ไม่ได้:** κ = 1 คือค่าของ SM เอง และ Koide ถูกใส่เข้าไปเอง
- **ดูงานเดิม:** [0.17_Mass_Generation ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.17_Mass_Generation) หรือ `git show archive/legacy-2026-11:topics/0.17_Mass_Generation/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** `docs/data/external/particle_physics/pdg`
- **ข้อมูลที่คืนมา 2026-11-29:** 6 ไฟล์ใน `Data/` (**แก้ 2026-11-30:** เดิมเขียนว่าเป็นข้อมูลจริง แต่ยังไม่ได้ตรวจ บางไฟล์ไม่ใช่ข้อมูลจริง ดู `docs/meta/RESTORED_DATA_AUDIT_2026-11-30.md`; ไฟล์ข้อมูลและไฟล์อ้างอิงของงานเดิม ไม่รวมโค้ด ผลลัพธ์ของโมเดล และไฟล์ governance) ยังไม่ได้ตรวจกับแหล่งต้นทางและยังไม่ลงทะเบียนใน `docs/standard/data_manifest.json` ก่อนใช้ใน Test Card ต้องตรวจและลงทะเบียนตาม STANDARD §7

## จุดเริ่มที่เสนอ (AI)

Card v2 ทำให้มวลทุกตัวเป็นอัตราส่วนของ coupling แต่ลำดับขั้นยังอยู่ คำถามคือ UET ให้เหตุผลของค่า coupling ได้ไหม

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
