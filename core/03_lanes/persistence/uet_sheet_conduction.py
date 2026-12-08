"""Wave FC1 (topic 0.2): do the flat sheets SH1 needs survive thermal conduction?

Question (author 2026-12-07: "แผ่นรอดการนำความร้อนไหม", then "คำนวณเลย"; the question is an AI choice following SH1).
SH1 found that t_cool/t_ff ~ 10 needs perturbations about 24 times wider than thick (radial half-thickness 0.092,
0.053, 0.029, 0.012 r0 for l = 1, 2, 4, 10) and that without conduction the thinnest sheets always grow fastest.
Conduction warms a cool sheet from its hot surroundings; below the Field length it wins over cooling.
Field: Field length (Field 1965 [recall]); Spitzer conductivity kappa = 1.84e-5 T^(5/2) / ln Lambda erg/s/cm/K with
ln Lambda ~ 38 in clusters (Spitzer 1962; Sarazin 1988 [recall]); conduction in magnetised cluster gas runs along field
lines and may be suppressed across tangled fields by factors 1e-1 to 1e-3 (field estimates vary; no value is adopted
here); thermal instability with anisotropic conduction makes filaments along field lines (Sharma et al. 2010;
McCourt et al. 2012 [recall]); Halpha clusters have core entropy below ~30 keV cm^2, read as a Field-length condition
(Voit et al. 2008 [recall]). Cooling function: Tozzi & Norman 2001 fit, Z = 1/3 (8.6e-3 kT^-1.7 + 5.8e-2 kT^0.5 +
6.3e-2) 1e-22 erg cm^3/s, kT in keV [recall], used only for the normalisation. Not UET-distinct. Mapping: AI, as SH1.

Model [AI derivation]: the SH1 atmosphere (q = 1, so T is constant; n ~ r^-p, p = 1.65), made physical by choosing
T, the release radius r0 and t_cool/t_ff = R0 at r0. Ionised gas mu = 0.6, n_e = 0.52 n, n_H = 0.44 n (AI values).
Results [AI derivation; checked in core/05_tests/physics/test_sheet_conduction.py]
1. Hydrostatic: g = (kT / mu m_p) p / r, so t_ff = sqrt(2 r / g) = r sqrt(2 mu m_p / (p k T)); t_cool = (3/2) n k T /
   (n_e n_H Lambda) = R0 t_ff fixes n at r0.
2. Isobaric entropy perturbation with conduction: (P / (gamma - 1)) d(delta ln K)/dt gains kappa_eff k_par^2 T delta T / T
   with delta T / T = delta ln K / gamma, so conduction damps at D = (2/5) kappa_eff k_par^2 / (n k_B), and SH1's
   dispersion becomes s (s - 1/t_TI + D) + f N^2 = 0, t_TI = t_cool / 0.9. Growth needs D < 1/t_TI, i.e.
   k_par < k_F, k_F^2 = (0.9 / t_cool) n k_B / ((2/5) kappa_eff); Field length lambda_F = 2 pi / k_F ~ kappa_eff^(1/2).
   Isotropic (or field across the sheet): k_par ~ k_r = pi / Delta; field along the sheet: k_par = k_h = sqrt(L) / r.
3. Conduction share x = D t_TI = (k_par / k_F)^2: the sheet survives if x < 1, and keeps most of its cooling if x << 1.
   At fixed t_cool/t_ff, t_cool and t_ff scale as r and n as 1/r, so lambda_F / r0 and x do not depend on r0.
4. At t_cool/t_ff = 10, unsuppressed Spitzer conduction gives lambda_F = 1.6, 2.1, 2.7, 3.6 r0 for kT = 1, 2, 4, 8 keV
   (16-145 kpc for r0 = 10-40 kpc): longer than the radius itself. The SH1 sheets then have x = 78-390 (l = 1) and
   are wiped out if conduction crosses them; they survive only if it is suppressed below 1.3e-2 to 2.6e-3 of Spitzer
   (l = 1) or 2.2e-4 to 4.4e-5 (l = 10). With the field along the sheet (conduction only along its width) and no
   suppression, x = 0.13-0.66 for l = 1 (survives, losing up to 2/3 of its growth), 0.40-2.0 for l = 2 and 7-37 for
   l = 10, so narrower sheets still need suppression along the field. The electron mean free path is at most 0.034
   of the l = 1 half-thickness, so unsaturated conduction is consistent.
   Inference (not computed): flat sheets need magnetic fields lying along them; observed Halpha filaments are often
   radial (e.g. Perseus [recall]), while these sheets are thin in the radial direction, a tension to check.
Numbers: topics/0.2_Black_Hole_Physics/Result/fc1_sheet_conduction_2026-12-07.json (script
core/03_lanes/persistence/fc1_sheet_conduction_scan.py).

Where it fails: linear survival only (the nonlinear sheet of SH1 is not rerun with conduction); unsaturated
Spitzer conduction (the electron mean free path is checked, not modelled); the suppression factor is unknown and is
scanned, not chosen; isothermal power-law atmosphere; free-free slope for the growth rate with a fitted cooling
normalisation; no magnetic tension, rotation or turbulence.
"""

from __future__ import annotations

from math import log, pi, sqrt

K_B, M_P, KEV, KPC = 1.380649e-16, 1.67262e-24, 1.602177e-9, 3.0857e21
MU, NE_FRAC, NH_FRAC = 0.6, 0.52, 0.44
LN_LAMBDA = 38.0
P_SLOPE = 1.65  # SH1 atmosphere (q = 1, alpha_K = 1.1)


def cooling_function(kt_kev: float) -> float:
    """Tozzi & Norman 2001 fit, Z = 1/3, erg cm^3/s."""
    return (8.6e-3 * kt_kev**-1.7 + 5.8e-2 * kt_kev**0.5 + 6.3e-2) * 1e-22


def spitzer_kappa(t_k: float) -> float:
    return 1.84e-5 * t_k**2.5 / LN_LAMBDA


def gravity(r_cm: float, kt_kev: float, p: float = P_SLOPE) -> float:
    """Result 1: g = (kT / mu m_p) p / r for an isothermal n ~ r^-p atmosphere."""
    return kt_kev * KEV / (MU * M_P) * p / r_cm


def free_fall_time(r_cm: float, kt_kev: float, p: float = P_SLOPE) -> float:
    return sqrt(2.0 * r_cm / gravity(r_cm, kt_kev, p))


def cooling_time(n: float, kt_kev: float) -> float:
    return 1.5 * n * kt_kev * KEV / (NE_FRAC * NH_FRAC * n * n * cooling_function(kt_kev))


def density_for_ratio(R0: float, r_cm: float, kt_kev: float, p: float = P_SLOPE) -> float:
    """Total particle density n at r with t_cool / t_ff = R0."""
    t_target = R0 * free_fall_time(r_cm, kt_kev, p)
    return 1.5 * kt_kev * KEV / (NE_FRAC * NH_FRAC * cooling_function(kt_kev) * t_target)


def conduction_rate(kappa: float, k_par: float, n: float) -> float:
    """Result 2: damping rate of an isobaric entropy perturbation, (2/5) kappa k^2 / (n k_B)."""
    return 0.4 * kappa * k_par**2 / (n * K_B)


def growth_rate(t_cool: float, d_cond: float, f: float = 0.0, n2: float = 0.0) -> float:
    """Largest Re s of s (s - 0.9/t_cool + D) + f N^2 = 0."""
    b = 0.9 / t_cool - d_cond
    disc = b * b - 4.0 * f * n2
    return 0.5 * b + (0.5 * sqrt(disc) if disc > 0.0 else 0.0)


def field_length(t_cool: float, kappa: float, n: float) -> float:
    """lambda_F = 2 pi / k_F, k_F^2 = (0.9 / t_cool) n k_B / ((2/5) kappa)."""
    return 2.0 * pi / sqrt(0.9 / t_cool * n * K_B / (0.4 * kappa))


def electron_mfp(t_k: float, n_e: float) -> float:
    """Spitzer electron mean free path, ~23 kpc (T/1e8 K)^2 (n_e/1e-3)^-1 (Sarazin 1988 [recall]), cm."""
    return 23.0 * KPC * (t_k / 1e8) ** 2 / (n_e / 1e-3)


def sheet_survival(kt_kev: float, r0_kpc: float, R0: float, suppression: float, delta_r0: float, l: int) -> dict:
    """Result 3 at the release radius: conduction share x for isotropic and along-sheet field."""
    r = r0_kpc * KPC
    t_k = kt_kev * KEV / K_B
    n = density_for_ratio(R0, r, kt_kev)
    tc = cooling_time(n, kt_kev)
    kap = suppression * spitzer_kappa(t_k)
    lam = field_length(tc, kap, n)
    k_r, k_h = pi / (delta_r0 * r), sqrt(l * (l + 1)) / r
    t_ti = tc / 0.9
    return {"n": n, "n_e": NE_FRAC * n, "t_cool_yr": tc / 3.156e7, "lambda_F_kpc": lam / KPC,
            "x_isotropic": conduction_rate(kap, k_r, n) * t_ti, "x_along_sheet": conduction_rate(kap, k_h, n) * t_ti,
            "mfp_over_delta": electron_mfp(t_k, NE_FRAC * n) / (delta_r0 * r)}


def max_suppression_for_survival(kt_kev, r0_kpc, R0, delta_r0, l, x_max=1.0):
    """Largest suppression factor (kappa / kappa_Spitzer) with x_isotropic <= x_max; x is linear in it."""
    return x_max / sheet_survival(kt_kev, r0_kpc, R0, 1.0, delta_r0, l)["x_isotropic"]


if __name__ == "__main__":
    print(sheet_survival(3.0, 10.0, 10.0, 1.0, 0.092, 1), log(2))
