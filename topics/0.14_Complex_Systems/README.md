# 0.14 ระบบซับซ้อน (Complex Systems)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน งานตาม Standard v2 เริ่ม 2026-11-30
> Wave 2026-12-02: HB1 (`C_HOUSE_BIRTH`, L1) บ้านที่เกิดใหม่ ดู `Doc/R13*`
> Waves 2026-12-01: NV1 (`C_NEWS_VALUE`, L1) ดู `Doc/R7*`
> Waves 2026-12-01: PS1 (`C_PAIR_STORE`, L1) ดู `Doc/R6*`
> Waves 2026-12-01: OS2 (`C_L3_STORE_NETWORK`, L1) ดู `Doc/R5*`
> Waves 2026-12-01: OS1 (`C_L3_ONE_STORE`, L1) สมการทุนเดียว ดู `Doc/R3F*`, `Doc/R3G*`
> Waves 2026-12-01: HS1 (`C_L3_HOUSE_STORE`, L1) ขั้น R2 ดู `Doc/R2*`
> Waves 2026-11-30: EQ1 (`C_ONE_MEASURE`, L1) ดู [`core/SYNTHESIS_AUDIT.md`](../../core/SYNTHESIS_AUDIT.md) 7.13 และ [`docs/meta/FIELD_MAPS_2026-11-30.md`](../../docs/meta/FIELD_MAPS_2026-11-30.md)
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

มีตัววัดเดียวของ "ดุลยภาพ" หรือความซับซ้อนที่ใช้ได้กับหลายระบบไหม (หัวใจ, ระบบวิกฤต, เศรษฐกิจ, ภูมิอากาศ)

## ปัญหาจริงในวงการตอนนี้

self-organized criticality (Bak 1987), ตัววัด HRV และทฤษฎีวิกฤตใช้กันในหลายสาขา แต่ไม่มีตัววัดร่วมที่วงการยอมรับ

(AI สรุปจากความรู้ทั่วไป ยังไม่ได้ทำ field map ตาม §16.1 ต้องตรวจแหล่งอ้างอิงก่อนใช้)

## คำอธิบายของผู้เขียน

เป้าหมายของผู้เขียน: โมเดลคำนวณชุดเดียวที่ใส่ข้อมูลอะไรก็ได้ ใช้กับหลายระบบซ้อนกัน (`core/AUTHOR_PROPOSITION.md` §4)

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** ตัววัด HRV จาก PhysioNet และ engine ของ SOC กับเศรษฐศาสตร์
- **ทำไมยังใช้ไม่ได้:** ค่า "equilibrium score" ภายในไม่ได้มาจากสมการแกน
- **ดูงานเดิม:** [0.14_Complex_Systems ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.14_Complex_Systems) หรือ `git show archive/legacy-2026-11:topics/0.14_Complex_Systems/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** `docs/data/external/biophysics/hrv`, `biophysics/eeg`
- **ข้อมูลที่คืนมา 2026-11-29:** 44 ไฟล์ใน `Data/` (**แก้ 2026-11-30:** เดิมเขียนว่าเป็นข้อมูลจริง แต่ยังไม่ได้ตรวจ บางไฟล์ไม่ใช่ข้อมูลจริง ดู `docs/meta/RESTORED_DATA_AUDIT_2026-11-30.md`; ไฟล์ข้อมูลและไฟล์อ้างอิงของงานเดิม ไม่รวมโค้ด ผลลัพธ์ของโมเดล และไฟล์ governance) ยังไม่ได้ตรวจกับแหล่งต้นทางและยังไม่ลงทะเบียนใน `docs/standard/data_manifest.json` ก่อนใช้ใน Test Card ต้องตรวจและลงทะเบียนตาม STANDARD §7

## จุดเริ่มที่เสนอ (AI)

เชื่อมกับชั้น 3 (อายุ τ = F/P และการคัดสรร) ก่อน แล้วเลือกระบบที่วัด F และ P ได้แยกกัน

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
