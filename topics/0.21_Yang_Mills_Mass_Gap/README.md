# 0.21 mass gap ของ Yang–Mills (Yang Mills Mass Gap)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน ยังไม่มีงานตาม Standard v2 ไม่มี claim
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

ทำไม gluon ที่ไม่มีมวลรวมกันแล้วมีมวล (mass gap) และ UET ให้กลไกได้ไหม

## ปัญหาจริงในวงการตอนนี้

เป็นปัญหา Millennium ทางคณิตศาสตร์ lattice QCD คำนวณมวล glueball ได้แล้ว แต่ยังไม่มีบทพิสูจน์

(AI สรุปจากความรู้ทั่วไป ยังไม่ได้ทำ field map ตาม §16.1 ต้องตรวจแหล่งอ้างอิงก่อนใช้)

## คำอธิบายของผู้เขียน

ภาพเดิมของหัวข้อ (มกราคม 2026): mass gap คือต้นทุนเริ่มต้นของข้อมูลในสุญญากาศ ดู `git show aa4df9750:research_uet/topics/0.21_Yang_Mills_Mass_Gap/README.md` ถ้อยคำในหน้านั้น AI ช่วยเขียน ใช้เป็นเจตนาของโจทย์ได้ ส่วนตัวเลขและคำอ้างเป็น `LEGACY_UNREVIEWED`

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** การ sweep พารามิเตอร์ให้ตรงกับมวล glueball
- **ทำไมยังใช้ไม่ได้:** action ไม่มี gauge sector และค่าได้จากการ sweep
- **ดูงานเดิม:** [0.21_Yang_Mills_Mass_Gap ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.21_Yang_Mills_Mass_Gap) หรือ `git show archive/legacy-2026-11:topics/0.21_Yang_Mills_Mass_Gap/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** `docs/data/external/particle_physics/glueball`

## จุดเริ่มที่เสนอ (AI)

ทำร่วมกับ 0.6 และ 0.17 หลังตัดสินเรื่อง gauge sector

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
