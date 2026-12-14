"""Do the neutralising electrons' X-rays close the colliding-beam p-B11 route? (topic 0.32, 2026-12-14).

Physics in words: colliding_beam_pb11_gain.py found the best beam gain 0.88 with 100 keV electrons, because hot
electrons drag the ions less. But hot electrons also radiate X-rays (bremsstrahlung) as they swerve past the ions
and each other, and that loss was not counted. Cold electrons drag hard; hot electrons radiate hard. This wave
puts both on one ledger and asks whether any electron temperature leaves a gain above 1.

Method (power per unit volume; every term scales as density squared, so density cancels):
  - fusion:        P_f  = n_p n_B sigma_f v Q, v = relative speed at centre-of-mass energy E_cm
  - scattering:    P_s  = n_p n_B sigma_tr v E_cm   (as in colliding_beam_pb11_gain.py, lnL = 10)
  - electron drag: P_d  = n_p v_p (dE/dx)_e on the protons (Sivukhin / NRL, lnL = 10); drag on the boron beam left
                   out (favours fusion)
  - X-rays:        P_x  = K n_e^2 sqrt(T_e) [sum_i Z_i^2 n_i/n_e g_ei + g_ee] (Xie 2024 relativistic fits, from
                   relativistic_brems_pb11_margin.py)
  - gain G = P_f / (P_s + P_d + P_x).
  p:B = 1 [AI choice] with n_e = 6 n_B; sigma_f flat 1.2 b (generous, as before). Proton lab speed: proton beam on
  boron at rest with the same E_cm [AI simplification].
Not included: cyclotron radiation, beam re-focusing loss, scattering inside each beam. Not UET-distinct.
Note: Doc/NOTE_COLLIDING_BEAM_ELECTRON_XRAYS_2026-12-14.md.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alpha_proton_avalanche as av
import colliding_beam_pb11_gain as cb
import relativistic_brems_pb11_margin as rb

KEV_J = 1.602176634e-16
AMU_KG = 1.66053907e-27
MU = 1.007 * 11.009 / (1.007 + 11.009) * AMU_KG
X = 1.0
N_B = 1.0e26                 # m^-3; cancels
N_P, N_E = X * N_B, (X + 5) * N_B

def e_drag_kev_per_m(e_lab_kev, t_e):
    v2 = 2 * e_lab_kev * av.KEV / av.M_P
    xs = av.M_E * v2 / (2 * t_e * av.KEV)
    n_e_cgs = N_E * 1e-6
    per_cm = 4 * math.pi * n_e_cgs * av.E_CGS ** 4 * av.LNL / (av.M_E * v2) * (av.psi(xs) - av.M_E / av.M_P * xs * av.dpsi(xs)) / av.KEV
    return per_cm * 100

def brems(t_e):
    t = t_e / 511.0
    ions = (N_P * rb.g_ei(t, 1) + 25 * N_B * rb.g_ei(t, 5)) / N_E
    return rb.K_KEV * N_E ** 2 * math.sqrt(t_e) * (ions + rb.g_ee(t))

def powers(e_cm_mev, t_e, sig_b=1.2, lnl=10.0):
    v = math.sqrt(2 * e_cm_mev * 1e3 * KEV_J / MU)
    e_lab = e_cm_mev * 12 / 11 * 1e3
    v_p = math.sqrt(2 * e_lab * KEV_J / (1.007 * AMU_KG))
    pf = N_P * N_B * sig_b * 1e-28 * v * cb.Q_MEV * 1e3 * KEV_J
    ps = N_P * N_B * cb.sigma_tr_barn(e_cm_mev, lnl) * 1e-28 * v * e_cm_mev * 1e3 * KEV_J
    pd = N_P * v_p * e_drag_kev_per_m(e_lab, t_e) * KEV_J
    px = brems(t_e)
    return pf, ps, pd, px

if __name__ == "__main__":
    pf, ps, pd, px = powers(2.0, 1e-3)
    print(f"check: without X-rays and with this script's p:B the ion-only gain at 2 MeV = {pf/ps:.3f} "
          f"(colliding_beam_pb11_gain.py: {cb.g_ion(2.0, 1.2, 10.0):.3f})")
    print(f"check: brems scales as n^2: {brems(100.0):.3e} W/m^3 at n_B = 1e26")
    print("\n E_cm (MeV) | T_e (keV) | G no X-rays | G with X-rays | X-ray share of loss")
    best = (0, None)
    for e in (0.6, 1.0, 2.0, 3.0):
        for te in (1.0, 3.0, 10.0, 30.0, 100.0, 300.0):
            pf, ps, pd, px = powers(e, te)
            g0, g1 = pf / (ps + pd), pf / (ps + pd + px)
            best = max(best, (g1, (e, te)))
            print(f"   {e:4.1f} | {te:6.1f} | {g0:6.3f} | {g1:7.4f} | {px/(ps+pd+px):.2f}")
    print(f"\nbest gain with X-rays: {best[0]:.4f} at E_cm, T_e = {best[1]}")
    fine = max((powers(e / 10, te)[0] / sum(powers(e / 10, te)[1:]), e / 10, te)
               for e in range(6, 31) for te in range(20, 501, 10))
    print(f"fine scan (E_cm 0.6-3.0 MeV, T_e 20-500 keV): best gain {fine[0]:.4f} at E_cm {fine[1]:.1f} MeV, T_e {fine[2]} keV")
