# 0.2 หลุมดำ (Black Hole Physics)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน งานแรกตาม Standard v2: wave BH1 2026-11-30 (`C_ORBIT_HOLE_EXCHANGE`, L1) ดู [`Doc/LITERATURE_MAP_ORBIT_AND_HOLE_2026-11-30.md`](Doc/LITERATURE_MAP_ORBIT_AND_HOLE_2026-11-30.md)
> Waves 2026-11-30: BH2 (`C_HOLE_ENGINE`, L1) ดู [`core/SYNTHESIS_AUDIT.md`](../../core/SYNTHESIS_AUDIT.md) 7.13 และ [`docs/meta/FIELD_MAPS_2026-11-30.md`](../../docs/meta/FIELD_MAPS_2026-11-30.md)
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

หลุมดำมีบทบาทอะไรในการจัดระเบียบของจักรวาล และภายในหลุมดำเป็นอย่างไร (singularity)

## ปัญหาจริงในวงการตอนนี้

GR ผ่านการทดสอบเงาหลุมดำของ EHT (M87*, Sgr A*) และคลื่นความโน้มถ่วง ปัญหาเปิดคือ singularity และ information paradox ส่วนข้อเสนอ cosmological coupling (Farrah et al. 2023) ยังถกกันอยู่

(AI สรุปจากความรู้ทั่วไป ยังไม่ได้ทำ field map ตาม §16.1 ต้องตรวจแหล่งอ้างอิงก่อนใช้)

## คำอธิบายของผู้เขียน

ภาพของผู้เขียน 2026-11-17: สสารไหลรวมเป็นหลุมดำ ของที่โคจรรอบใช้พลังงานร่วมกับมัน และหลุมดำ "ขูด space ไปก่อน" (`core/AUTHOR_PROPOSITION.md` §4)

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** เทียบขนาดเงาของ EHT ด้วย 5.2 R_s และ potential แบบอิ่มตัวที่แกนกลาง
- **ทำไมยังใช้ไม่ได้:** ขนาดเงาเป็นสูตร GR ตรงๆ ส่วน potential อิ่มตัวเป็น heuristic ที่ยังไม่ได้ lock สเกล
- **ดูงานเดิม:** [0.2_Black_Hole_Physics ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.2_Black_Hole_Physics) หรือ `git show archive/legacy-2026-11:topics/0.2_Black_Hole_Physics/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** `docs/data/external/gravity/gwtc`, `gravity/gw170817`
- **ข้อมูลที่คืนมา 2026-11-29:** 6 ไฟล์ใน `Data/` (**แก้ 2026-11-30:** เดิมเขียนว่าเป็นข้อมูลจริง แต่ยังไม่ได้ตรวจ บางไฟล์ไม่ใช่ข้อมูลจริง ดู `docs/meta/RESTORED_DATA_AUDIT_2026-11-30.md`; ไฟล์ข้อมูลและไฟล์อ้างอิงของงานเดิม ไม่รวมโค้ด ผลลัพธ์ของโมเดล และไฟล์ governance) ยังไม่ได้ตรวจกับแหล่งต้นทางและยังไม่ลงทะเบียนใน `docs/standard/data_manifest.json` ก่อนใช้ใน Test Card ต้องตรวจและลงทะเบียนตาม STANDARD §7

## จุดเริ่มที่เสนอ (AI)

เริ่มจากคำอธิบายของผู้เขียนข้างบน แปลงเป็นคำถามที่วัดได้ (เช่น การแลกพลังงานกับสสารที่โคจรรอบ) แล้วทำ field map

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
