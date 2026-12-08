# 0.1 ความเร็วการหมุนของดาราจักร (Galaxy Rotation Problem)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน งานตาม Standard v2 เริ่ม 2026-11-30
> Waves 2026-11-30: NM1 (`C_BURN_GRAVITY`, L1) ดู [`core/SYNTHESIS_AUDIT.md`](../../core/SYNTHESIS_AUDIT.md) 7.13 และ [`docs/meta/FIELD_MAPS_2026-11-30.md`](../../docs/meta/FIELD_MAPS_2026-11-30.md)
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

ทำไมดาวที่ขอบดาราจักรหมุนเร็วเกินกว่ามวลที่มองเห็นจะดึงไว้ได้ UET อธิบายได้ไหม และต้องมีสสารมืดหรือไม่

## ปัญหาจริงในวงการตอนนี้

มีสามสำนักหลัก: halo ของสสารมืดใน ΛCDM (เช่น NFW), MOND ที่มีค่าความเร่ง a₀ และความสัมพันธ์ radial acceleration relation (McGaugh et al. 2016) ที่ข้อมูลตามได้แน่นมาก และสสารมืดแบบคลื่น (fuzzy dark matter) ข้อมูลหลักคือ SPARC 175 ดาราจักร

แผนที่สาขา (2026-11-30): [LITERATURE_MAP_GALAXY_ROTATION](Doc/LITERATURE_MAP_GALAXY_ROTATION_2026-11-30.md)

## คำอธิบายของผู้เขียน

ภาพเดิมของหัวข้อ (มกราคม 2026): ไม่สมมติอนุภาคสสารมืด ใช้ "Information Recoil Field" แทน ดู `git show 341fc2650:research_uet/topics/0.1_Galaxy_Rotation_Problem/README.md` ถ้อยคำในหน้านั้น AI ช่วยเขียน ใช้เป็นเจตนาของโจทย์ได้ ส่วนตัวเลขและคำอ้างเป็น `LEGACY_UNREVIEWED`

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** engine ของหัวข้อเอง (Engine_Galaxy_V3) เทียบกับ SPARC 154 แถวที่เก็บไว้ในเครื่อง
- **ทำไมยังใช้ไม่ได้:** ใช้สมการเชื่อมแบบ heuristic และมีการ fit ค่า ไม่ได้มาจากสมการแกน และ gate ไม่ผ่าน การคัดกรอง 2026-11-16 บอกด้วยว่าแรงจาก scalar ของ Card v1 เป็น Yukawa ที่ลดลงเร็ว รูปไม่ตรงกับ curve ที่แบน (AI)
- **ดูงานเดิม:** [0.1_Galaxy_Rotation_Problem ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.1_Galaxy_Rotation_Problem) หรือ `git show archive/legacy-2026-11:topics/0.1_Galaxy_Rotation_Problem/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** ไฟล์ SPARC ในงานเดิมไม่ใช่ค่าจริงของ SPARC (ตรวจ 2026-11-30) ต้องโหลดจากต้นทาง; ข้อมูลภายนอกที่ใกล้เคียงบน main: `docs/data/external/cosmology/cosmicflows`
- **ข้อมูลที่คืนมา 2026-11-29:** 12 ไฟล์ใน `Data/` (**แก้ 2026-11-30:** เดิมเขียนว่าเป็นข้อมูลจริง แต่ยังไม่ได้ตรวจ บางไฟล์ไม่ใช่ข้อมูลจริง ดู `docs/meta/RESTORED_DATA_AUDIT_2026-11-30.md`; ไฟล์ข้อมูลและไฟล์อ้างอิงของงานเดิม ไม่รวมโค้ด ผลลัพธ์ของโมเดล และไฟล์ governance) ยังไม่ได้ตรวจกับแหล่งต้นทางและยังไม่ลงทะเบียนใน `docs/standard/data_manifest.json` ก่อนใช้ใน Test Card ต้องตรวจและลงทะเบียนตาม STANDARD §7

## จุดเริ่มที่เสนอ (AI)

candidate A ของการคัดกรอง (`docs/meta/TOPIC_DISTINCTNESS_SCREEN_2026-11-16.md`): ให้ ψ เป็นสสารมืดแบบเบามาก ไม่ใช่แรงใหม่ เริ่มจาก field map ของ RAR, MOND และ fuzzy dark matter

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
