"""Test Card T048: does the one-slot seed survive the measured spectral index? (topic 0.26)

Brief: topics/0.26_Cosmic_Dynamic_Frame/Doc/PROPOSAL_T048_SEED_SPECTRAL_INDEX_2026-12-09.md.
Prediction (wave RH1, uet_seed_reheating.py): with mu = 1, N_* = 53.68 for any reheating; allowing H at pivot exit
to differ from H at the end of inflation (V_*/rho_end from 1 to 10, AI choice) gives N_* = 53.68-54.83. In the
slow-roll attractor class n_s = 1 - 2/N_*, so the band is n_s = 0.9627-0.9635.

Data: ACT DR6 (Louis et al. 2025, arXiv 2503.14452) main LCDM table, row n_s, column P-ACT (primary), columns
P-ACT-LB and the last one (reported); Planck 2018 X (arXiv 1807.06211) abstract n_s (reported). The ACT table is a
PDF; text is taken with poppler's pdftotext -layout.

Do not run against the data before the card is APPROVED by the author. The script checks that, and the sha256 of
each data file against docs/standard/data_manifest.json.
"""

from __future__ import annotations

import hashlib
import importlib
import json
import math
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T048.json"
OUT = ROOT / "topics/0.26_Cosmic_Dynamic_Frame/Result/t048_seed_spectral_index.json"
ACT_ID = "ACT_DR6_LCDM_MAIN_TABLE"
PLANCK_ID = "PLANCK2018_X_ABSTRACT"
ACT_COLUMNS = ["ACT", "Planck", "W-ACT", "P-ACT", "P-ACT-LB", "P-ACT-LB-last"]
NUM_PM = re.compile(r"([0-9]\.[0-9]+)\s*\S{1,3}\s*([0-9]\.[0-9]+)")


def _approved() -> bool:
    if not CARD.exists():
        return False
    card = json.loads(CARD.read_text(encoding="utf-8"))
    return card.get("status") == "APPROVED" and card.get("approval", {}).get("role") == "AUTHOR"


def _data_path(data_id: str) -> Path:
    man = json.loads((ROOT / "docs/standard/data_manifest.json").read_text(encoding="utf-8"))
    entry = next(e for e in man["entries"] if e["data_id"] == data_id)
    path = ROOT / entry["path"]
    if hashlib.sha256(path.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit(f"{data_id}: data sha256 does not match the manifest")
    return path


def prediction_band() -> tuple[float, float]:
    rh = importlib.import_module("core.03_lanes.observation.uet_seed_reheating")
    n_lo = rh.n_star(1.0)
    n_hi = n_lo + 0.5 * math.log(10.0)
    return rh.ns_class(n_lo), rh.ns_class(n_hi)


def pull(band: tuple[float, float], value: float, sigma: float) -> float:
    lo, hi = band
    nearest = min(max(value, lo), hi)
    return (nearest - value) / sigma


def verdict(z: float) -> str:
    if abs(z) <= 2.0:
        return "PASS"
    if abs(z) > 3.0:
        return "FAIL"
    return "INCONCLUSIVE"


def act_ns(pdf: Path) -> dict:
    text = subprocess.run(["pdftotext", "-layout", str(pdf), "-"], capture_output=True, check=True).stdout.decode(
        "utf-8", errors="replace")
    row = next(line for line in text.splitlines() if line.strip().startswith("ns ") and "[" not in line)
    pairs = NUM_PM.findall(row)
    if len(pairs) != len(ACT_COLUMNS):
        raise SystemExit(f"ACT n_s row: expected {len(ACT_COLUMNS)} value pairs, found {len(pairs)}")
    return {c: (float(v), float(s)) for c, (v, s) in zip(ACT_COLUMNS, pairs)}


def planck_ns(tex: Path) -> tuple[float, float]:
    m = re.search(r"n_\\mathrm\{s\}\s*=\s*([0-9.]+)\s*\\pm\s*([0-9.]+)", tex.read_text(encoding="utf-8"))
    if m is None:
        raise SystemExit("Planck abstract: n_s not found")
    return float(m.group(1)), float(m.group(2))


def main() -> None:
    if not _approved():
        raise SystemExit("T048 is not APPROVED by the author; refusing to read data values")
    band = prediction_band()
    act = act_ns(_data_path(ACT_ID))
    pl = planck_ns(_data_path(PLANCK_ID))
    rows = {k: {"n_s": v, "sigma": s, "z": pull(band, v, s)} for k, (v, s) in act.items()}
    rows["Planck2018_X"] = {"n_s": pl[0], "sigma": pl[1], "z": pull(band, *pl)}
    out = {"test_id": "T048", "prediction_band_ns": band, "data": rows,
           "outcome": verdict(rows["P-ACT"]["z"]), "judged_on": "P-ACT"}
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":  # pragma: no cover
    sys.exit(main())
