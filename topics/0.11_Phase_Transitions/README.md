# 0.11 การเปลี่ยนสถานะ (Phase Transitions)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน งานตาม Standard v2 เริ่ม 2026-11-30
> Waves 2026-11-30: RP1 (`C_RIPENING_SELECTION`, L1), AG1 (`C_SCALE_FREE_BURN`, L1) ดู [`core/SYNTHESIS_AUDIT.md`](../../core/SYNTHESIS_AUDIT.md) 7.13 และ [`docs/meta/FIELD_MAPS_2026-11-30.md`](../../docs/meta/FIELD_MAPS_2026-11-30.md)
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

การเปลี่ยนสถานะระหว่างระเบียบกับความไร้ระเบียบเกิดขึ้นอย่างไร และการต่อกันของสสารกับ space ทำให้ค่าวิกฤตหรือการแยกเฟสต่างจากเดิมไหม

## ปัญหาจริงในวงการตอนนี้

renormalization group ให้ exponent วิกฤตครบ (เช่น β ของ 3D Ising ราว 0.326) และสมการ Cahn–Hilliard ใช้กับการแยกเฟส

(AI สรุปจากความรู้ทั่วไป ยังไม่ได้ทำ field map ตาม §16.1 ต้องตรวจแหล่งอ้างอิงก่อนใช้)

## คำอธิบายของผู้เขียน

ภาพเดิมของหัวข้อ (มกราคม 2026): การเปลี่ยนเฟสคือภูมิประเทศของ V(C) และ spinodal คือสมดุลที่ไม่เสถียร ดู `git show 341fc2650:research_uet/topics/0.11_Phase_Transitions/README.md` ถ้อยคำในหน้านั้น AI ช่วยเขียน ใช้เป็นเจตนาของโจทย์ได้ ส่วนตัวเลขและคำอ้างเป็น `LEGACY_UNREVIEWED`

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** benchmark exponent β และการจำลอง Cahn–Hilliard แบบ normalize; บน main เหลือ 8 ไฟล์ที่ calculation contract lock ไว้ (pilot matter–space phase coupling)
- **ทำไมยังใช้ไม่ได้:** ค่าวิกฤตเป็นของวงการ และการจำลองไม่มีหน่วยจริง
- **ดูงานเดิม:** [0.11_Phase_Transitions ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.11_Phase_Transitions) หรือ `git show archive/legacy-2026-11:topics/0.11_Phase_Transitions/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** `docs/data/external/condensed_matter/phase_transitions`
- **ข้อมูลที่คืนมา 2026-11-29:** 8 ไฟล์ใน `Data/` (**แก้ 2026-11-30:** เดิมเขียนว่าเป็นข้อมูลจริง แต่ยังไม่ได้ตรวจ บางไฟล์ไม่ใช่ข้อมูลจริง ดู `docs/meta/RESTORED_DATA_AUDIT_2026-11-30.md`; ไฟล์ข้อมูลและไฟล์อ้างอิงของงานเดิม ไม่รวมโค้ด ผลลัพธ์ของโมเดล และไฟล์ governance) ยังไม่ได้ตรวจกับแหล่งต้นทางและยังไม่ลงทะเบียนใน `docs/standard/data_manifest.json` ก่อนใช้ใน Test Card ต้องตรวจและลงทะเบียนตาม STANDARD §7

## จุดเริ่มที่เสนอ (AI)

ดู `MATTER_SPACE_PHASE_PILOT_SPEC.md` ในโฟลเดอร์นี้ก่อน แล้วถามว่าการต่อกับ space ให้ผลที่วัดได้ตรงไหน

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
