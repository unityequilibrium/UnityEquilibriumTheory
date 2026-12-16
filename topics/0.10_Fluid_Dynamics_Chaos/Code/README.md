# Code ของหัวข้อ 0.10

โค้ดของหัวข้อนี้อยู่ใน core เพราะทุก wave derive จาก parent action ตัวเดียวกัน และหัวข้ออื่นใช้ต่อได้ (ผู้เขียนเลือก 2026-12-10: เก็บโค้ดใน core แล้วทำหน้าหัวข้อให้ครบ) ไฟล์ในตารางล็อก sha256 ไว้ใน FORMAL contract ห้ามย้ายโดยไม่สร้าง contract ใหม่

| Wave | โมดูล | เทสต์ฟิสิกส์ | Contract |
|---|---|---|---|
| H1 | `core/03_lanes/open_system/uet_fluid_from_action.py` | `core/05_tests/physics/test_fluid_from_action.py` (123) | `h1_fluid_from_action_formal.json` |
| H2 | `core/03_lanes/open_system/uet_pipe_burn.py` | `core/05_tests/physics/test_pipe_burn.py` (73) | `h2_pipe_burn_formal.json` |
| H3 | `core/03_lanes/open_system/uet_gas_viscosity.py` | `core/05_tests/physics/test_gas_viscosity.py` (83) | `h3_gas_viscosity_formal.json` |
| H4 | `core/03_lanes/open_system/uet_cascade_throughput.py` | `core/05_tests/physics/test_cascade_throughput.py` (72) | `h4_cascade_throughput_formal.json` |
| H5 | `core/03_lanes/open_system/uet_chaos_information.py` | `core/05_tests/physics/test_chaos_information.py` (27) | `h5_chaos_information_formal.json` |
| H6 | `core/03_lanes/open_system/uet_superfluid_o2.py` | `core/05_tests/physics/test_superfluid_o2.py` (113) | `h6_superfluid_o2_formal.json` |
| H7 | `core/03_lanes/open_system/uet_puff_ledger.py` | `core/05_tests/physics/test_puff_ledger.py` (74) | `h7_puff_ledger_formal.json` |

Contract อยู่ใน `core/00_governance/calculation_contracts/` ตัวเลขในวงเล็บคือจำนวนเทสต์ที่ผ่าน

รันเทสต์ทั้งหมดของหัวข้อ (จากรากของ repo):

```
.venv/Scripts/python.exe -m pytest -q core/05_tests/physics/test_fluid_from_action.py core/05_tests/physics/test_pipe_burn.py core/05_tests/physics/test_gas_viscosity.py core/05_tests/physics/test_cascade_throughput.py core/05_tests/physics/test_chaos_information.py core/05_tests/physics/test_superfluid_o2.py core/05_tests/physics/test_puff_ledger.py
```

H4 และ H5 ใช้เวลาราว 1–1.5 นาทีต่อไฟล์ ไม่มีโค้ดเดิม (legacy) ในโฟลเดอร์นี้ งานเดิมอยู่ที่ tag `archive/legacy-2026-11`
