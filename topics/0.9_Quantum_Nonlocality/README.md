# 0.9 ความไม่เฉพาะที่ของควอนตัม (Quantum Nonlocality)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน งานตาม Standard v2 เริ่ม 2026-11-30
> Waves 2026-12-01: PS1 (`C_PAIR_STORE`, L1) ดู `topics/0.14_Complex_Systems/Doc/R6*`
> Waves 2026-11-30: NL1 (`C_SHARED_STORE`, L1) ดู [`core/SYNTHESIS_AUDIT.md`](../../core/SYNTHESIS_AUDIT.md) 7.13 และ [`docs/meta/FIELD_MAPS_2026-11-30.md`](../../docs/meta/FIELD_MAPS_2026-11-30.md)
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

ทำไม correlation แบบ Bell เกิดขึ้น และความคิดเรื่องเส้นใยเชิง topology ของ UET อธิบายได้ไหม

## ปัญหาจริงในวงการตอนนี้

กลศาสตร์ควอนตัมทายค่า Tsirelson 2√2 และการทดลองแบบปิดช่องโหว่ (Hensen et al. 2015) ยืนยันแล้ว

(AI สรุปจากความรู้ทั่วไป ยังไม่ได้ทำ field map ตาม §16.1 ต้องตรวจแหล่งอ้างอิงก่อนใช้)

## คำอธิบายของผู้เขียน

ภาพเดิมของหัวข้อ (มกราคม 2026): entanglement คือ "ที่อยู่ร่วม" ใน information field ดู `git show 341fc2650:research_uet/topics/0.9_Quantum_Nonlocality/README.md` ถ้อยคำในหน้านั้น AI ช่วยเขียน ใช้เป็นเจตนาของโจทย์ได้ ส่วนตัวเลขและคำอ้างเป็น `LEGACY_UNREVIEWED`

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** benchmark CHSH เทียบกับข้อมูล Hensen 2015
- **ทำไมยังใช้ไม่ได้:** ได้ค่าเท่าควอนตัมมาตรฐาน ส่วนคำอธิบายแบบเส้นใยยังไม่มี derivation
- **ดูงานเดิม:** [0.9_Quantum_Nonlocality ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.9_Quantum_Nonlocality) หรือ `git show archive/legacy-2026-11:topics/0.9_Quantum_Nonlocality/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** ข้อมูลอยู่ในงานเดิมใน tag
- **ข้อมูลที่คืนมา 2026-11-29:** 9 ไฟล์ใน `Data/` (**แก้ 2026-11-30:** เดิมเขียนว่าเป็นข้อมูลจริง แต่ยังไม่ได้ตรวจ บางไฟล์ไม่ใช่ข้อมูลจริง ดู `docs/meta/RESTORED_DATA_AUDIT_2026-11-30.md`; ไฟล์ข้อมูลและไฟล์อ้างอิงของงานเดิม ไม่รวมโค้ด ผลลัพธ์ของโมเดล และไฟล์ governance) ยังไม่ได้ตรวจกับแหล่งต้นทางและยังไม่ลงทะเบียนใน `docs/standard/data_manifest.json` ก่อนใช้ใน Test Card ต้องตรวจและลงทะเบียนตาม STANDARD §7

## จุดเริ่มที่เสนอ (AI)

ต้องการคำอธิบายของผู้เขียนก่อนว่า UET มองความไม่เฉพาะที่อย่างไร

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
