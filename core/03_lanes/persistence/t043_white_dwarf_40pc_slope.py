"""Test Card T043: white dwarf luminosity-function slope in the Gaia 40 pc sample (per-star catalogue).

The prediction is the T008 one: Mestel cooling gives P ~ F^(7/2), and the A4 lifetime with the abundance law gives
d log10 Phi / d Mbol = 0.4 (n - 1)/n = 2/7 with n = 7/2 (uet_path_a_models.py). No parameter is fitted.

Method, fixed in PROPOSAL_BLIND_WD_40PC_CATALOGUE_2026-11-30.md before the download:
1. All rows and all spectral types; rows without Teff, logg or Mass are dropped and counted.
2. L = 4 pi sigma (G M / g) Teff^4 from the uncorrected Teff, logg and Mass; Mbol = 4.74 - 2.5 log10(L / Lsun).
3. Keep 6.0 <= Mbol < 13.5; no volume weights (volume-complete sample), no correction for unresolved binaries.
4. Slope s: maximum likelihood of p(M) proportional to 10^(s M) truncated to that range.
5. PASS if s > 0 and |log10(predicted/s)| <= 0.1; FAIL if s <= 0 or that value > 0.3; otherwise INCONCLUSIVE.
   Fewer than 100 stars in range is INCONCLUSIVE.
Reported but not deciding: DA stars only; Teffc and Massc with the same logg; the range 7.0 to 12.0.

This script REFUSES TO RUN until docs/standard/tests/T043.json has status APPROVED, and it checks the sha256 of the
catalogue against docs/standard/data_manifest.json. Not UET-distinct: 2/7 is Mestel's result.
"""

from __future__ import annotations

import hashlib
import importlib.util
import json
import math
from pathlib import Path

import numpy as np
from scipy.optimize import brentq

ROOT = Path(__file__).resolve().parents[3]
CARD = ROOT / "docs/standard/tests/T043.json"
MANIFEST = ROOT / "docs/standard/data_manifest.json"
DATA = ROOT / "docs/data/external/astronomy/white_dwarf_lf/obrien2024_40pc_tablea1.tsv"
DATA_ID = "OBRIEN2024_WD_40PC_TABLEA1"
SIGMA_SB, G_NEWTON, M_SUN, L_SUN, MBOL_SUN = 5.670374419e-5, 6.67430e-8, 1.98841e33, 3.828e33, 4.74  # cgs


def bolometric_magnitude(teff, logg, mass):
    luminosity = 4 * np.pi * SIGMA_SB * G_NEWTON * mass * M_SUN / 10.0**logg * teff**4
    return MBOL_SUN - 2.5 * np.log10(luminosity / L_SUN)


def mean_and_variance(a: float, width: float) -> tuple[float, float]:
    """Mean and variance of x on [0, width] for p(x) proportional to exp(a x)."""
    z = a * width
    if abs(z) < 1e-3:
        return width * (0.5 + z / 12), width**2 * (1 / 12 - z**2 / 240)
    mean = width / -math.expm1(-z) - 1 / a
    return mean, 1 / a**2 - width**2 / (4 * math.sinh(z / 2) ** 2)


def ml_slope(magnitudes, low: float, high: float) -> tuple[float, float]:
    """Maximum-likelihood slope in dex per mag on [low, high), and its Fisher standard error."""
    x, width = np.asarray(magnitudes, float) - low, high - low
    if x.size == 0 or x.min() < 0 or x.max() >= width:
        raise ValueError("magnitudes must be non-empty and inside the range")
    target = float(x.mean())
    a = brentq(lambda t: mean_and_variance(t, width)[0] - target, -60 / width, 60 / width, xtol=1e-13)
    sigma = 1 / math.sqrt(x.size * mean_and_variance(a, width)[1])
    return a / math.log(10), sigma / math.log(10)


def verdict(predicted: float, observed: float, stars: int) -> str:
    if stars < 100:
        return "INCONCLUSIVE"
    if observed <= 0:
        return "FAIL"
    deviation = abs(math.log10(predicted / observed))
    return "PASS" if deviation <= 0.1 else ("FAIL" if deviation > 0.3 else "INCONCLUSIVE")


def predicted_slope() -> float:
    path = ROOT / "core/03_lanes/persistence/uet_path_a_models.py"
    spec = importlib.util.spec_from_file_location("t043_path_a", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.luminosity_function_slope_per_mag(module.burn_exponent_from_luminosity_law(3.5))


def load_rows() -> list[dict[str, str]]:
    card = json.loads(CARD.read_text(encoding="utf-8"))
    if card.get("status") != "APPROVED" or "approval" not in card:
        raise SystemExit("T043 is not approved: refusing to open the catalogue")
    entries = {e["data_id"]: e for e in json.loads(MANIFEST.read_text(encoding="utf-8"))["entries"]}
    raw = DATA.read_bytes()
    if hashlib.sha256(raw).hexdigest() != entries[DATA_ID]["sha256"]:
        raise SystemExit(f"sha256 mismatch for {DATA_ID}")
    lines = [ln for ln in raw.decode("utf-8").splitlines() if ln.strip() and not ln.startswith("#")]
    head = lines[0].split("\t")
    return [dict(zip(head, (c.strip() for c in ln.split("\t")))) for ln in lines[3:]]


def measure(rows, low=6.0, high=13.5, teff="Teff", mass="Mass") -> dict:
    complete = [r for r in rows if r[teff] and r["logg"] and r[mass]]
    values = np.array([[float(r[teff]), float(r["logg"]), float(r[mass])] for r in complete])
    magnitudes = bolometric_magnitude(*values.T)
    used = magnitudes[(magnitudes >= low) & (magnitudes < high)]
    out = {"dropped": len(rows) - len(complete), "stars": int(used.size), "slope": None, "sigma": None}
    if used.size >= 2:
        out["slope"], out["sigma"] = ml_slope(used, low, high)
    return out


def compute() -> dict:
    rows, predicted = load_rows(), predicted_slope()
    main = measure(rows)
    outcome = "INCONCLUSIVE" if main["slope"] is None else verdict(predicted, main["slope"], main["stars"])
    return {"predicted_slope": predicted, "main": main, "outcome": outcome,
            "reported_only": {"DA": measure([r for r in rows if r["SpType"].startswith("DA")]),
                              "corrected_teff_mass": measure(rows, teff="Teffc", mass="Massc"),
                              "range_7_12": measure(rows, 7.0, 12.0)}}


if __name__ == "__main__":
    print(json.dumps(compute(), indent=2))
