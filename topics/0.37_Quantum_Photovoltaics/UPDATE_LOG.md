# Hardening Update Log: 0.37_Quantum_Photovoltaics

## 2026-12-14 — สรุปหัวข้อ 0.37: ขีดจำกัดกับสถิติจริงของวงการ
ทำ: คำนวณขีดจำกัดที่เงื่อนไขเดียวกับที่วงการวัดสถิติไว้ (25 C, จำนวนรอยต่อและการรวมแสงตามของจริง) แล้วสรุปทั้งชุดใน Code/limits_vs_records.py และ Doc/SUMMARY_LIMITS_VS_RECORDS_2026-12-14.md
ผล: สถิติของวงการอยู่ที่ 78-95 % ของขีดจำกัดตัวเอง (GaAs 95 %, แผงซิลิคอน 86 %, tandem ซิลิคอน-perovskite 85 %, สี่รอยต่อที่ 665 เท่า 78 %); เซลล์ที่ดีที่สุดของโลก 47.6 % (สี่รอยต่อ 665 เท่า) เท่ากับขีดจำกัดสามรอยต่อที่ไม่รวมแสงพอดี; คำตอบของหัวข้อคือชั้นเดียวไปไม่ถึง 45-48 % (ตันที่ 30.5 %) สามชั้นไปถึงได้ ส่วนสองชั้นต้องรวมแสง
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct ทั้งชุด; ค่าสถิติบางตัวเป็น [recall] ที่ยังยืนยันไม่ได้ และบางตัวมาจากแหล่งการค้าแหล่งเดียว
ถัดไป: ถ้าจะทำต่อต้องใช้สเปกตรัม AM1.5G จริง ซึ่งต้องขออนุญาตดาวน์โหลด มิฉะนั้นถือว่าหัวข้อนี้ตอบคำถามของตัวเองครบแล้ว

## 2026-12-14 — How many degrees can passive cooling take off, and what is it worth?
ทำ: แก้สมดุลพลังงานของแผงหาอุณหภูมิเซลล์ โดยผูกกับประสิทธิภาพจาก wave ก่อนให้แก้พร้อมกัน ใน Code/passive_cooling_balance.py และ Doc/NOTE_PASSIVE_COOLING_BALANCE_2026-12-14.md
ผล: การพาความร้อนด้วยอากาศเป็นตัวกำหนดอุณหภูมิ ไม่ใช่ค่าการแผ่รังสี การเพิ่ม emissivity 0.85 เป็น 0.97 ได้แค่ -3.3 K (+0.21 จุด) ส่วนการให้อากาศไหลผ่านได้ -15.3 K (+0.98 จุด); ผลนี้แก้ wave ก่อน แผงสามชั้นที่ระบายอากาศได้อยู่ที่ 41.5 C และได้ 46.9 % ซึ่งอยู่ในช่วง 45-48 % ของงานเดิม ที่ไปไม่ถึงคือการอ่านแบบ "สีทาผนังชั้นเดียว" ซึ่งตันที่ 30 %
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ตรวจอิสระผ่าน (เงื่อนไข NOCT ของวงการได้ 42.5 C เทียบ 45 C ที่วงการอ้าง [recall])
ถัดไป: ใช้สเปกตรัม AM1.5G จริง (ต้องขออนุญาตดาวน์โหลด) หรือสรุปหัวข้อ 0.37 เป็นตารางเดียวแล้วเทียบกับสถิติประสิทธิภาพจริงของวงการ

## 2026-12-14 — Does the legacy 45-48 % survive at a real roof temperature?
ทำ: คำนวณประสิทธิภาพเทียบอุณหภูมิเซลล์ 300-340 K สำหรับ 1, 2, 3 ชั้น ใน Code/tandem_temperature.py และ Doc/NOTE_TANDEM_TEMPERATURE_2026-12-14.md
ผล: ทุกแบบเสียสัดส่วนเท่ากันราว 0.13 % ของผลผลิตตัวเองต่อ 1 K การสูญเสียเป็นเรื่องแรงดันล้วน (กระแสไม่เปลี่ยนเลย กระแสมืดขึ้น 352 เท่า); ที่หลังคาร้อน 65 C สามชั้นเหลือ 45.3 % สองชั้นเหลือ 39.8 % และทางสองชั้นที่ 15 ดวงอาทิตย์เหลือ 43.3 % ช่วง 45-48 % จึงเป็นของเครื่องสามชั้นที่ระบายความร้อน ไม่ใช่สีทาผนัง
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; คำทำนายของ AI ที่ว่าชั้นช่องว่างกว้างจะเสียสัดส่วนน้อยกว่านั้นผิด บันทึกไว้ใน docstring แล้ว
ถัดไป: ใช้สเปกตรัม AM1.5G จริง (ต้องขออนุญาตดาวน์โหลด) หรือดูว่าการระบายความร้อนแบบ passive กดอุณหภูมิเซลล์ได้กี่องศา

## 2026-12-14 — Three layers, and the concentration two layers need for 45-48 %
ทำ: คำนวณขีดจำกัดสามชั้น และหาว่าสองชั้นต้องรวมแสงกี่เท่าถึงจะถึง 45-48 % ใน Code/tandem_three_and_concentration.py และ Doc/NOTE_TANDEM_THREE_AND_CONCENTRATION_2026-12-14.md
ผล: สามชั้นได้ 47.8 % (อนุกรม) และ 48.5 % (แยกสาย) จึงครอบคลุมช่วง 45-48 % ของงานเดิมได้โดยไม่ต้องรวมแสง; สองชั้นถึง 45 % ที่ 15 ดวงอาทิตย์ และ 48 % ที่ 205 ดวงอาทิตย์; กำไรต่อชั้นที่เพิ่มลดลงตามคาด (+11.7 จุดจาก 1 เป็น 2 ชั้น, +6.3 จุดจาก 2 เป็น 3)
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct; ตรวจอิสระผ่าน (ชั้นเดียวที่รวมแสงเต็มท้องฟ้าได้ 40.7 % ตรงกับที่วงการอ้างราว 40 % [recall])
ถัดไป: ใช้สเปกตรัม AM1.5G จริงแทนวัตถุดำ (ต้องขออนุญาตดาวน์โหลด) แล้วตรวจว่าตัวเลขทั้งชุดขยับเท่าไร

## 2026-12-14 — What can a two-layer tandem reach?
ทำ: คำนวณขีดจำกัด detailed balance ของ tandem สองชั้น ทั้งแบบต่ออนุกรม (2 ขั้ว) และแยกสาย (4 ขั้ว) ด้วยสมมติฐานเดียวกับ wave ก่อน ใน Code/tandem_detailed_balance.py และ Doc/NOTE_TANDEM_DETAILED_BALANCE_2026-12-14.md
ผล: สองชั้นได้สูงสุด 41.9 % (อนุกรม, 1.64/0.94 eV) และ 42.2 % (แยกสาย, 1.80/0.94 eV) เทียบกับชั้นเดียว 30.5 %; ค่า 45-48 % ของ engine ยังเกินที่สองชั้นทำได้ ต้องสามชั้นขึ้นไปหรือรวมแสง; perovskite บน silicon (1.68/1.12 eV) เสีย 4.2 จุดจากการต่ออนุกรม (36.5 เทียบ 40.7 %)
ระดับ: sandbox ไม่มี claim; ไม่ใช่ UET-distinct (Shockley-Queisser 1961, De Vos 1980)
ถัดไป: คำนวณสามชั้น และดูว่าต้องรวมแสงกี่เท่าถึงจะถึง 45-48 % ด้วยสองชั้น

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
