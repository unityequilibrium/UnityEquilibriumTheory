"""Sandbox diagnostic (no claim, no card) after the T044 FAIL: where does the CMB chi2 of HDE c = 1 come from?
Run from the repository root: python -X utf8 topics/0.3_Cosmology_Hubble_Tension/Code/t044_split_cmb_chi2.py. Uses the T044 best-fit points from the run output."""
import importlib
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, ".")
t44 = importlib.import_module("core.03_lanes.scalar_tensor.t044_hde_c1_bao_sn_cmb")
t041, cmbm, t040 = t44.t041, t44.cmbm, t44.t040
run = json.loads(Path("topics/0.3_Cosmology_Hubble_Tension/Result/T044_run_2026-12-02.json").read_text(encoding="utf-8"))
t041._check_hashes()
data = t041.load()
mean, icov = data["cmb"]
cov = np.linalg.inv(icov)
sig = np.sqrt(np.diag(cov))
out = {"cmb_mean_R_lA_ob": mean.tolist(), "cmb_sigma": sig.tolist()}


def cmb_pulls(R, lA, ob):
    d = np.array([R, lA, ob]) - mean
    return {"R": R, "lA": lA, "ob": ob, "pull_sigma": (d / sig).tolist(), "chi2": float(d @ icov @ d),
            "chi2_R_alone": float((d[0] / sig[0]) ** 2), "chi2_lA_alone": float((d[1] / sig[1]) ** 2)}


# 1. CMB residuals at the two best fits (full data)
Om, ob, om = run["full"]["hde_c1_best"]
E, R, lA, omf, a_s = t44.hde(1.0, Om, ob, om)
out["c1_best"] = cmb_pulls(R, lA, ob)
Oml, obl, oml = run["full"]["lcdm_best"]
El, Rl, lAl = t041._analytic(Oml, -1.0, 0.0, obl, oml)
out["lcdm_best"] = cmb_pulls(Rl, lAl, obl)
# BAO+SN part
out["c1_best"]["chi2_late"] = float(t040.chi2(data, E))
out["lcdm_best"]["chi2_late"] = float(t040.chi2(data, El))


# 2. Same densities (LCDM best): compare distance to z* by redshift band
def integrand_parts(Efun, Om_, om_, ob_, cuts):
    zs = cmbm.z_star(ob_, om_)
    edges = [0.0] + [z for z in cuts if z < zs] + [zs]
    parts = []
    for z0, z1 in zip(edges[:-1], edges[1:]):
        x, w = np.polynomial.legendre.leggauss(400)
        # integrate in ln(1+z)
        u0, u1 = math.log1p(z0), math.log1p(z1)
        u = 0.5 * (u1 - u0) * x + 0.5 * (u1 + u0)
        z = np.expm1(u)
        a = 1.0 / (1.0 + z)
        parts.append(float(0.5 * (u1 - u0) * np.sum(w * (1.0 + z) / Efun(a))))
    return edges, parts


Or = Oml * cmbm.r_ratio(oml)
omp = t44.omega_de_path(1.0, Oml, Or)


def E_hde(a):
    a = np.asarray(a, dtype=float)
    return np.sqrt((Oml * a**-3 + Or * a**-4) / (1.0 - omp(np.log(a))))


def E_l(a):
    a = np.asarray(a, dtype=float)
    return np.sqrt(Oml * a**-3 + Or * a**-4 + (1.0 - Oml - Or))


cuts = [0.5, 1.0, 2.5, 10.0, 100.0]
edges, ph = integrand_parts(E_hde, Oml, oml, obl, cuts)
_, pl = integrand_parts(E_l, Oml, oml, obl, cuts)
out["same_density_bands"] = [{"z": [e0, e1], "D_hde": a, "D_lcdm": b, "diff": a - b}
                             for e0, e1, a, b in zip(edges[:-1], edges[1:], ph, pl)]
out["same_density_total"] = {"D_hde": sum(ph), "D_lcdm": sum(pl), "rel_diff": sum(ph) / sum(pl) - 1}
_, R_h, lA_h, _, _ = t44.hde(1.0, Oml, obl, oml)
out["same_density_cmb_hde"] = cmb_pulls(R_h, lA_h, obl)
# dark-energy fraction along the way (same densities)
zz = [0.0, 0.5, 1.0, 2.5, 5.0, 10.0, 100.0, 1000.0]
out["omega_de_hde_vs_lcdm"] = [{"z": z, "hde": float(omp(-math.log1p(z))),
                                "lcdm": float((1 - Oml - Or) / E_l(1 / (1 + z)) ** 2)} for z in zz]
# w(z) of HDE c=1
out["w_hde"] = [{"z": z, "w": -1 / 3 - 2 * math.sqrt(float(omp(-math.log1p(z)))) / 3} for z in zz[:6]]


# 3. Mechanism split: HDE c=1 at LCDM densities, but dark energy set to the LCDM value above z_cut
def lA_hybrid(zcut):
    # E^2 = matter + radiation + de; replace de above zcut by Lambda
    def E2(a):
        a = np.asarray(a, dtype=float)
        z = 1 / a - 1
        mr = Oml * a**-3 + Or * a**-4
        de_h = mr * omp(np.log(a)) / (1 - omp(np.log(a)))
        de = np.where(z < zcut, de_h, (1 - Oml - Or))
        return np.sqrt(mr + de)
    a_s = 1 / (1 + cmbm.z_star(obl, oml))
    x, wg = t44._X, t44._WG
    u = 0.5 * math.log(a_s) * (1 - x)
    au = np.exp(u)
    D = float(0.5 * -math.log(a_s) * np.sum(wg / (au * E2(au))))
    aa = 0.5 * a_s * (x + 1)
    cs = 1 / np.sqrt(3 * (1 + 0.75 * obl / cmbm.OMEGA_GAMMA * aa))
    rs = float(0.5 * a_s * np.sum(wg * cs / (aa * aa * E2(aa))))
    return {"zcut": zcut, "R": math.sqrt(Oml) * D, "lA": math.pi * D / rs}


out["hybrid_de_lambda_above_zcut"] = [lA_hybrid(zc) for zc in (0.5, 1.0, 2.5, 10.0, 1e9)]
print(json.dumps(out, indent=1))
