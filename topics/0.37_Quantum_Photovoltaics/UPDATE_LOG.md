# Hardening Update Log: 0.37_Quantum_Photovoltaics

## 2026-12-13 — Can a one-layer solar paint reach 45-48 %?
ทำ: คำนวณขีดจำกัด detailed balance (Shockley-Queisser) ด้วยดวงอาทิตย์ blackbody 5778 K ใน Code/detailed_balance_limit.py และ Doc/NOTE_DETAILED_BALANCE_2026-12-13.md
ผล: ชั้นเดียวได้สูงสุด 30.5 % ที่ 1.26 eV; perovskite 1.55 eV ได้ 29.0 %; ค่า 45-48 % ใน engine ต้องใช้หลายชั้น (tandem)
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; 0.45/0.48 และเกณฑ์ 28.5 % เป็น LEGACY_UNREVIEWED
ถัดไป: คำนวณซ้ำด้วยสเปกตรัม AM1.5G (ต้องขออนุญาตดาวน์โหลด) และรัน tandem สองชั้น

## 2026-11-15 — Is the current profile checker covered without claiming a physical simulation?
ทำ: ใช้ตัวเปรียบเทียบกลางและ 23 software regression cases พร้อม output isolation, input rejection และ CLI ผลลบ
ผล: 23/23 ผ่าน; โปรไฟล์และ artifact เก่าไม่เปลี่ยน เป็นเพียงการเทียบค่าที่ให้มากับ min/max
ระดับ: ไม่เปลี่ยน claim หรือสถานะฟิสิกส์; เส้นทาง engine/research และ physical correspondence ยังไม่ครอบคลุม
ถัดไป: ตรวจข้อกำหนดและ ownership ของเส้นทางอื่นโดยไม่ใช้ profile PASS รับรองแทน
commit: this commit

## Wave 1 (2026-07-30) - Standard Governance & Structural Rollout
- **Action:** Consolidated directory structure to 6x4 Grid standard.
- **Governance:** Deployed `VERIFICATION_SPEC.md`, `LIMITATIONS.md`, `FORMULA_AUDIT.md`, and `UPDATE_LOG.md`.
- **Claim Restraint:** Reframed status to `Tier D / Future Concept / Proposal Model`. Removed inflated status badges.
- **Controlling Blocker:** Requires empirical dataset ingestion in `Data/05_Simulation/` and standard verifier script execution.
