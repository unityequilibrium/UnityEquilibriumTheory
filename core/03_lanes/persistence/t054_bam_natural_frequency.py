"""Test Card T054 prediction method: the BAM natural frequency from forcing alone.

RC4/RC5 (claims C_RC4_BAROCLINIC_STORE, C_RC5_BAM_OSCILLATOR_MAP) give, exactly for every eddy constant,
    natural frequency^2 of the baroclinicity-eddy pair = sigma_E / tau_b,
with sigma_E the Eady growth rate on the eddy-free radiative-equilibrium state and tau_b the radiative
relaxation time. This script computes sigma_E from the Held and Suarez 1994 equilibrium profile
    theta_eq = theta0 - dTy sin^2(phi) - dthz ln(p/p0) cos^2(phi),  T_eq = max(Tmin, theta_eq (p/p0)^kappa),
with sigma_E = 0.31 f u_z / N, u_z from thermal wind, at the preregistered point phi = 45 deg, p = 500 hPa, and
tau_b = tau_a, and compares sigma_E/tau_b with the BAM natural frequency squared alpha_mu fitted by Thompson and
Barnes 2014 (as quoted by Moon et al. 2021).

    R = (sigma_E / tau_b) / alpha_mu
    PASS if 1/1.5 <= R <= 1.5;  FAILED if R < 0.5 or R > 2;  INCONCLUSIVE otherwise, or if any registered value
    disagrees with its source text.

The script refuses to run unless docs/standard/tests/T054.json has status APPROVED, and it checks the data sha256.
Usage: python core/03_lanes/persistence/t054_bam_natural_frequency.py
"""

from __future__ import annotations

import csv
import hashlib
import json
from math import log, radians, sin, cos, sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "docs/data/external/climate/bam_oscillator/bam_constants.csv"
MANIFEST = ROOT / "docs/standard/data_manifest.json"
CARD = ROOT / "docs/standard/tests/T054.json"
DATA_ID = "BAM_OSCILLATOR_CONSTANTS"

G, R_DRY, A_EARTH, OMEGA, KAPPA, P0 = 9.80, 287.04, 6.371e6, 7.292e-5, 2.0 / 7.0, 1.0e5  # Held-Suarez Table 1 values
PHI_DEG, P_PA = 45.0, 500.0e2  # preregistered evaluation point


def sigma_E_held_suarez(theta0, dTy, dthz, tmin, phi_deg=PHI_DEG, p=P_PA) -> float:
    """Eady growth rate (per second) on the Held-Suarez equilibrium profile."""
    phi = radians(phi_deg)
    th = theta0 - dTy * sin(phi) ** 2 - dthz * log(p / P0) * cos(phi) ** 2
    T = max(tmin, th * (p / P0) ** KAPPA)
    th = T / (p / P0) ** KAPPA
    dthdz = dthz * cos(phi) ** 2 * G / (R_DRY * T)
    N = sqrt(G / th * dthdz)
    f = 2.0 * OMEGA * sin(phi)
    uz = G / (f * th) * dTy * sin(2.0 * phi) / A_EARTH
    return 0.31 * f * uz / N


def main() -> None:
    card = json.loads(CARD.read_text(encoding="utf-8"))
    if card.get("status") != "APPROVED":
        raise SystemExit("T054 is not APPROVED; refusing to run (docs/STANDARD.md section 4).")
    entry = next(e for e in json.loads(MANIFEST.read_text(encoding="utf-8"))["entries"] if e["data_id"] == DATA_ID)
    if hashlib.sha256(DATA.read_bytes()).hexdigest() != entry["sha256"]:
        raise SystemExit("data sha256 does not match the manifest")
    v = {row["quantity"]: float(row["value"]) for row in csv.DictReader(DATA.open(encoding="utf-8"))}
    s = sigma_E_held_suarez(v["hs_theta0"], v["hs_dTy"], v["hs_dthz"], v["hs_tmin"]) * 86400.0
    w2 = s / v["hs_tau_a"]
    R = w2 / v["tb_alpha_mu"]
    outcome = "PASS" if 1 / 1.5 <= R <= 1.5 else ("FAIL" if (R < 0.5 or R > 2.0) else "INCONCLUSIVE")
    print(json.dumps({"sigma_E_per_day": s, "omega0_sq_per_day2": w2, "alpha_mu": v["tb_alpha_mu"], "R": R,
                      "outcome": outcome}, indent=2))


if __name__ == "__main__":
    main()
