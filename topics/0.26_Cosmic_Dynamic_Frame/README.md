# 0.26 กรอบการเคลื่อนที่ของจักรวาล (Cosmic Dynamic Frame)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน ยังไม่มีงานตาม Standard v2 ไม่มี claim
> Wave 2026-12-02: TR1 (`C_TRACE_STORE`, L1) FR1 (`C_FRAME_STORE`, L1) HR1 (`C_HEAT_REVERSAL`, L1) และ MB1 (`C_MOTION_STORE`, L1, ดู `Doc/R12*`) ดู `Doc/R11*`
> 2026-12-03: แผนที่สาขา dipole ของจักรวาล (R15) ดู `Doc/LITERATURE_MAP_COSMIC_DIPOLE_2026-12-03.md`: กรอบของสสารที่ z ราว 1.5 เท่ากรอบ CMB ภายในราว 15% ไม่มีการ์ด
> 2026-12-24: พื้นฐานฟิสิกส์ในหน้าเดียว ร่าง 2: พลังงานไม่จบ แค่เปลี่ยนรูปและเปลี่ยนมือ (L0 รอผู้เขียนตัดสิน) ดู [`Doc/PHYSICS_BASE_ONE_PAGE_TH_2026-12-24.md`](Doc/PHYSICS_BASE_ONE_PAGE_TH_2026-12-24.md)
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

จักรวาลมีการเคลื่อนที่หรือการลากของ space แบบที่ 1 ที่วัดได้ไหม (การไหลของดาราจักร, แรงเสียดทานกับ space)

## ปัญหาจริงในวงการตอนนี้

วัดได้ทั้ง dipole ของ CMB และ bulk flow ของดาราจักร (Cosmicflows, Laniakea) Λ ไม่มีกรอบนิ่ง ส่วนความผิดปกติของ Pioneer อธิบายได้ด้วยแรงผลักจากความร้อน

(AI สรุปจากความรู้ทั่วไป ยังไม่ได้ทำ field map ตาม §16.1 ต้องตรวจแหล่งอ้างอิงก่อนใช้)

## คำอธิบายของผู้เขียน

ผู้เขียนแยก space สองแบบ และพูดเรื่องการเสียดสีกับ space แบบที่ 1 และการตกอิสระที่ไม่ฝืน (`core/AUTHOR_PROPOSITION.md` §4)

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** ภาพจำลองกรอบการเคลื่อนที่และตรวจความผิดปกติของ Pioneer
- **ทำไมยังใช้ไม่ได้:** เป็นแค่ gate ของการแสดงภาพ
- **ดูงานเดิม:** [0.26_Cosmic_Dynamic_Frame ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.26_Cosmic_Dynamic_Frame) หรือ `git show archive/legacy-2026-11:topics/0.26_Cosmic_Dynamic_Frame/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** `docs/data/external/cosmology/cosmicflows`, `cosmology/laniakea`, `spacecraft/pioneer_anomaly`
- **ข้อมูลที่คืนมา 2026-11-29:** 3 ไฟล์ใน `Data/` (**แก้ 2026-11-30:** เดิมเขียนว่าเป็นข้อมูลจริง แต่ยังไม่ได้ตรวจ บางไฟล์ไม่ใช่ข้อมูลจริง ดู `docs/meta/RESTORED_DATA_AUDIT_2026-11-30.md`; ไฟล์ข้อมูลและไฟล์อ้างอิงของงานเดิม ไม่รวมโค้ด ผลลัพธ์ของโมเดล และไฟล์ governance) ยังไม่ได้ตรวจกับแหล่งต้นทางและยังไม่ลงทะเบียนใน `docs/standard/data_manifest.json` ก่อนใช้ใน Test Card ต้องตรวจและลงทะเบียนตาม STANDARD §7

## จุดเริ่มที่เสนอ (AI)

เทียบกับ `C_B5_PORTAL_DRAG_BOUND` ที่มีอยู่แล้ว

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
