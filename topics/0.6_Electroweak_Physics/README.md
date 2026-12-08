# 0.6 แรงอ่อนไฟฟ้า (Electroweak Physics)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน ยังไม่มีงานตาม Standard v2 ไม่มี claim
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

UET ให้ค่ามุม Weinberg, มวล W และ Higgs, และค่าคงที่ Fermi ได้ไหม

## ปัญหาจริงในวงการตอนนี้

Standard Model fit ข้อมูลได้ดีมาก จุดที่ยังถกคือมวล W ของ CDF 2022 ซึ่งสูงกว่าผลของ ATLAS และ CMS

(AI สรุปจากความรู้ทั่วไป ยังไม่ได้ทำ field map ตาม §16.1 ต้องตรวจแหล่งอ้างอิงก่อนใช้)

## คำอธิบายของผู้เขียน

ภาพเดิมของหัวข้อ (มกราคม 2026): มุม Weinberg มาจากสมดุลของ coupling β และ κ ดู `git show 341fc2650:research_uet/topics/0.6_Electroweak_Physics/README.md` ถ้อยคำในหน้านั้น AI ช่วยเขียน ใช้เป็นเจตนาของโจทย์ได้ ส่วนตัวเลขและคำอ้างเป็น `LEGACY_UNREVIEWED`

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** verifier ที่เทียบกับค่าใน PDG
- **ทำไมยังใช้ไม่ได้:** action ของ UET ไม่มี gauge sector จึงยังไม่ได้คำนวณค่าเหล่านี้จากทฤษฎีจริง
- **ดูงานเดิม:** [0.6_Electroweak_Physics ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.6_Electroweak_Physics) หรือ `git show archive/legacy-2026-11:topics/0.6_Electroweak_Physics/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** `docs/data/external/particle_physics/pdg`
- **ข้อมูลที่คืนมา 2026-11-29:** 10 ไฟล์ใน `Data/` (**แก้ 2026-11-30:** เดิมเขียนว่าเป็นข้อมูลจริง แต่ยังไม่ได้ตรวจ บางไฟล์ไม่ใช่ข้อมูลจริง ดู `docs/meta/RESTORED_DATA_AUDIT_2026-11-30.md`; ไฟล์ข้อมูลและไฟล์อ้างอิงของงานเดิม ไม่รวมโค้ด ผลลัพธ์ของโมเดล และไฟล์ governance) ยังไม่ได้ตรวจกับแหล่งต้นทางและยังไม่ลงทะเบียนใน `docs/standard/data_manifest.json` ก่อนใช้ใน Test Card ต้องตรวจและลงทะเบียนตาม STANDARD §7

## จุดเริ่มที่เสนอ (AI)

ตัดสินก่อนว่า UET ต้องมี gauge sector หรือไม่ ถ้าไม่มี หัวข้อนี้เป็นแค่ขอบเขตของ portal coupling

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
