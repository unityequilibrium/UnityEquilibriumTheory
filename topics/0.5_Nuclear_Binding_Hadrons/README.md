# 0.5 พลังงานยึดเหนี่ยวนิวเคลียสและแฮดรอน (Nuclear Binding Hadrons)

> **สถานะ:** โฟลเดอร์โจทย์ คืนมา 2026-11-29 ตามคำสั่งผู้เขียน ยังไม่มีงานตาม Standard v2 ไม่มี claim
> โจทย์และสรุปในหน้านี้ AI เขียนจากชื่อหัวข้อและงานเดิม ผู้เขียนแก้ได้ทุกข้อ

## โจทย์

อะไรยึดนิวเคลียสไว้ และมวลของแฮดรอนกับรัศมีโปรตอนมาจากไหนในมุมของ UET

## ปัญหาจริงในวงการตอนนี้

สูตร SEMF กับ shell model อธิบายพลังงานยึดเหนี่ยวได้ดี lattice QCD คำนวณมวลแฮดรอนได้ ส่วนปัญหารัศมีโปรตอนตอนนี้วงการส่วนใหญ่ได้ราว 0.84 fm

(AI สรุปจากความรู้ทั่วไป ยังไม่ได้ทำ field map ตาม §16.1 ต้องตรวจแหล่งอ้างอิงก่อนใช้)

## คำอธิบายของผู้เขียน

ภาพเดิมของหัวข้อ (มกราคม 2026): Fe-56 เสถียรที่สุดเพราะอยู่ในสมดุลของ information field สูงสุด ดู `git show 341fc2650:research_uet/topics/0.5_Nuclear_Binding_Hadrons/README.md` ถ้อยคำในหน้านั้น AI ช่วยเขียน ใช้เป็นเจตนาของโจทย์ได้ ส่วนตัวเลขและคำอ้างเป็น `LEGACY_UNREVIEWED`

## งานเดิม (`LEGACY_UNREVIEWED` ใช้เป็นหลักฐานไม่ได้)

- **ทำอะไร:** แบบจำลองเชิงเรขาคณิตเทียบกับ AME2020 บางไอโซโทป
- **ทำไมยังใช้ไม่ได้:** ใช้สัมประสิทธิ์ SEMF ที่ fit มา เป็นแค่ benchmark ภายใน
- **ดูงานเดิม:** [0.5_Nuclear_Binding_Hadrons ที่ tag `archive/legacy-2026-11`](https://github.com/unityequilibrium/UnityEquilibriumTheory/tree/archive/legacy-2026-11/topics/0.5_Nuclear_Binding_Hadrons) หรือ `git show archive/legacy-2026-11:topics/0.5_Nuclear_Binding_Hadrons/README.md`
- **ข้อมูลภายนอกที่ใช้ได้:** `docs/data/external/particle_physics/ame2020`, `particle_physics/pdg`
- **ข้อมูลที่คืนมา 2026-11-29:** 11 ไฟล์ใน `Data/` (**แก้ 2026-11-30:** เดิมเขียนว่าเป็นข้อมูลจริง แต่ยังไม่ได้ตรวจ บางไฟล์ไม่ใช่ข้อมูลจริง ดู `docs/meta/RESTORED_DATA_AUDIT_2026-11-30.md`; ไฟล์ข้อมูลและไฟล์อ้างอิงของงานเดิม ไม่รวมโค้ด ผลลัพธ์ของโมเดล และไฟล์ governance) ยังไม่ได้ตรวจกับแหล่งต้นทางและยังไม่ลงทะเบียนใน `docs/standard/data_manifest.json` ก่อนใช้ใน Test Card ต้องตรวจและลงทะเบียนตาม STANDARD §7

## จุดเริ่มที่เสนอ (AI)

Card v2 บอกว่ามวลทุกตัวรวม Λ_QCD ต้องมาจาก field จึงเริ่มจากคำถามว่าเงื่อนไขนี้ให้อะไรที่ตรวจกับนิวเคลียสได้

## วิธีเริ่มวิจัย

1. ทำ field map ตาม `docs/STANDARD.md` §16.1 (โมเดลหลักของวงการ ข้อมูล และคู่แข่ง)
2. เขียน question brief ตาม §16.2 ก่อนร่าง Test Card ทุกครั้ง
3. โค้ดเดิมไม่ต้องดึงกลับ เขียนใหม่จากสมการแกน แต่อ่านงานเดิมเพื่อดูว่าผิดตรงไหนได้

## โครงสร้าง

ตาม `topics/For Work/10_Topic_Architecture_5x4.md`: `Code/`, `Data/`, `Doc/`, `Ref/`, `Result/`
โฟลเดอร์ย่อย (`01_Engine`, `02_Proof`, `03_Research`, `04_Competitor`, ...) และไฟล์ราก (`METHOD.md`, `DATA_MANIFEST.md`, `VERIFICATION_SPEC.md`, `BASELINE_COMPARISON.md`, `LIMITATIONS.md`)
สร้างเมื่อเริ่มใช้จริง จากแม่แบบใน `topics/For Work/`
