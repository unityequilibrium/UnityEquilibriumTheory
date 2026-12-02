"""Test Card T044 prediction method: holographic dark energy with c = 1 fixed by wave HC1 (C_HORIZON_CAPACITY_C)
against Planck 2018 distance priors plus DESI DR2 BAO and Pantheon+ (theory problem 5; topics 0.26 and 0.3).

Models (flat; matter, radiation r = omega_r / omega_m and dark energy; same data handling as T041):
    LCDM     free: Omega_m, omega_b, omega_m
    HDE c=1  rho_de = 3 M_P^2 / R_h^2, R_h the future event horizon         free: Omega_m, omega_b, omega_m
    HDE c    the same with c free (the field's model, rival)               free: Omega_m, c, omega_b, omega_m
HDE background [AI derivation, wave HC1 extended with radiation]: with x = ln a and Omega the dark-energy fraction,
    dOmega/dx = Omega [ (1 - Omega)(1 + 2 sqrt(Omega)/c) + Omega_r ],
    Omega_r = Or e^{-4x} (1 - Omega) / (Om e^{-3x} + Or e^{-4x}),   E^2 = (Om e^{-3x} + Or e^{-4x}) / (1 - Omega),
started at Omega(0) = 1 - Om - Or and integrated back to x = -20 (Li 2004 eq. 18 when Or = 0).
CMB, BAO and SN exactly as in T041 (Chen, Huang & Wang 2019 base LCDM block, n_s marginalised; BAO amplitude and SN
offset profiled; zHD > 0.01).
Decision (fixed in docs/standard/tests/T044.json): dchi2 = chi2_min(HDE c=1) - chi2_min(LCDM) on BAO + SN + CMB,
    same number of free parameters; PASS if dchi2 <= 4, FAIL if dchi2 > 9, INCONCLUSIVE otherwise.
Reported, not deciding: the same dchi2 on BAO + SN only, the free-c HDE best c with and without the CMB, the CMB
part of each chi2, w0 of the c = 1 best fit, and Omega_de at z*.

Do not run against the data before the card is APPROVED by the author. The script checks that, and the sha256 of every
data file against docs/standard/data_manifest.json, before it reads any value.
"""

from __future__ import annotations

import importlib
import json
import math

import numpy as np
from scipy.integrate import solve_ivp

t041 = importlib.import_module("core.03_lanes.scalar_tensor.t041_w_of_a_cmb_bao_sn")
cmbm = t041.cmbm
t040 = t041.t040
ROOT = t041.ROOT
CARD = ROOT / "docs/standard/tests/T044.json"
PASS_MAX, FAIL_MIN = 4.0, 9.0
X_MIN = -20.0
_X, _WG = t041._X, t041._WG


def _approved() -> bool:
    card = json.loads(CARD.read_text(encoding="utf-8"))
    return card.get("status") == "APPROVED" and card.get("approval", {}).get("role") == "AUTHOR"


def omega_de_path(c: float, Om: float, Or: float):
    """Omega_de(x) for flat matter + radiation + holographic energy with the future event horizon."""
    def rhs(x, y):
        o = min(max(y[0], 0.0), 1.0 - 1e-15)
        orad = Or * math.exp(-4.0 * x) * (1.0 - o) / (Om * math.exp(-3.0 * x) + Or * math.exp(-4.0 * x))
        return [o * ((1.0 - o) * (1.0 + 2.0 * math.sqrt(o) / c) + orad)]

    sol = solve_ivp(rhs, [0.0, X_MIN], [1.0 - Om - Or], method="DOP853", rtol=1e-10, atol=1e-14, dense_output=True)

    def omega(x):
        x = np.asarray(x, dtype=float)
        out = np.where(x >= X_MIN, sol.sol(np.clip(x, X_MIN, 0.0))[0], 0.0)
        return np.clip(out, 0.0, 1.0 - 1e-15)

    return omega


def hde(c: float, Om: float, omega_b: float, omega_m: float):
    """E(z) on Z_NODES, (R, l_A), and the path, for the holographic model (mirrors t041._analytic)."""
    Or = Om * cmbm.r_ratio(omega_m)
    om = omega_de_path(c, Om, Or)

    def E(a):
        a = np.asarray(a, dtype=float)
        return np.sqrt((Om * a**-3 + Or * a**-4) / (1.0 - om(np.log(a))))

    a_s = 1.0 / (1.0 + cmbm.z_star(omega_b, omega_m))
    u = 0.5 * math.log(a_s) * (1.0 - _X)
    au = np.exp(u)
    D = float(0.5 * -math.log(a_s) * np.sum(_WG / (au * E(au))))
    aa = 0.5 * a_s * (_X + 1.0)
    cs = 1.0 / np.sqrt(3.0 * (1.0 + 0.75 * omega_b / cmbm.OMEGA_GAMMA * aa))
    rs = float(0.5 * a_s * np.sum(_WG * cs / (aa * aa * E(aa))))
    return E(1.0 / (1.0 + t040.Z_NODES)), math.sqrt(Om) * D, math.pi * D / rs, om, a_s


def w0_of(c: float, Om: float, omega_m: float) -> float:
    o = float(omega_de_path(c, Om, Om * cmbm.r_ratio(omega_m))(0.0))
    return -1.0 / 3.0 - 2.0 * math.sqrt(o) / (3.0 * c)


def run() -> dict:
    if not _approved():
        raise RuntimeError("Test Card T044 is not APPROVED by the author: refusing to read the comparison data")
    t041._check_hashes()
    data = t041.load()
    from scipy.optimize import minimize
    opts = {"xatol": 1e-7, "fatol": 1e-5, "maxiter": 3000}

    def fit(model, starts, with_cmb):
        def f(p):
            Om, c, ob, om_ = (p[0], 1.0, p[1], p[2]) if model == "c1" else \
                ((p[0], None, p[1], p[2]) if model == "lcdm" else (p[0], p[1], p[2], p[3]))
            if not (0.05 < Om < 0.6 and 0.005 < ob < 0.05 and 0.05 < om_ < 0.3):
                return 1e9
            if model == "lcdm":
                E, R, lA = t041._analytic(Om, -1.0, 0.0, ob, om_)
            else:
                if not (0.2 < c < 3.0):
                    return 1e9
                E, R, lA = hde(c, Om, ob, om_)[:3]
            if with_cmb:
                return t041._chi2_all(data, E, R, lA, ob)[0]
            return t040.chi2(data, E)
        return min((minimize(f, s, method="Nelder-Mead", options=opts) for s in starts), key=lambda r: r.fun)

    s3 = ((0.31, 0.0224, 0.142), (0.29, 0.0226, 0.140))
    s4 = ((0.31, 1.0, 0.0224, 0.142), (0.31, 0.7, 0.0224, 0.142), (0.29, 0.5, 0.0226, 0.140))
    out = {}
    for tag, cmb in (("full", True), ("late", False)):
        l, h1, hc = fit("lcdm", s3, cmb), fit("c1", s3, cmb), fit("hdec", s4, cmb)
        out[tag] = {"chi2_lcdm": float(l.fun), "chi2_hde_c1": float(h1.fun), "chi2_hde_free_c": float(hc.fun),
                    "dchi2": float(h1.fun) - float(l.fun), "hde_c1_best": [float(v) for v in h1.x],
                    "hde_free_c_best": [float(v) for v in hc.x], "lcdm_best": [float(v) for v in l.x],
                    "w0_c1": w0_of(1.0, float(h1.x[0]), float(h1.x[2]))}
        if cmb:
            E, R, lA, om, a_s = hde(1.0, *h1.x)
            out[tag]["chi2_cmb_hde_c1"] = t041._chi2_all(data, E, R, lA, h1.x[1])[1]
            El, Rl, lAl = t041._analytic(l.x[0], -1.0, 0.0, l.x[1], l.x[2])
            out[tag]["chi2_cmb_lcdm"] = t041._chi2_all(data, El, Rl, lAl, l.x[1])[1]
            out[tag]["omega_de_at_zstar_c1"] = float(om(math.log(a_s)))
    d = out["full"]["dchi2"]
    out["outcome"] = "PASS" if d <= PASS_MAX else ("FAIL" if d > FAIL_MIN else "INCONCLUSIVE")
    out["n_bao"], out["n_sn"], out["n_cmb"] = int(len(data["bao"][0])), int(len(data["sn"][0])), 3
    return out


if __name__ == "__main__":
    print(json.dumps(run(), indent=1))
