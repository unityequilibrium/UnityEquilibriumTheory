"""Can p-B11 ions that are kept as beams (not a thermal plasma) fuse faster than Coulomb scattering spoils them?
(topic 0.32, 2026-12-14).

Physics in words: in a colliding-beam or electrostatic (IEC) device the protons and boron nuclei are kept moving
towards each other at the energy where p-B11 fuses best, instead of being heated into a Maxwellian. No thermal
plasma is needed, which is what a small device wants. But every close pass between two ions is far more likely to
deflect them a little (Coulomb scattering) than to fuse them. Many small deflections turn ordered beam motion into
random motion; the device must then spend energy to restore the beams. Electrons, needed to neutralise the charge,
also drag the ions. The question is the energy balance per fusion.

Method:
  1. Ion-ion only (best case, after Rider 1995 [recall]): relative motion at centre-of-mass energy E is randomised
     at the momentum-transfer cross-section sigma_tr = 4 pi b0^2 lnL, b0 = Z_p Z_B e^2 / (4 pi eps0 2 E) [AI choice of
     this standard form]. Each randomisation costs about E; each fusion gives Q = 8.68 MeV. Gain
     G_ion = sigma_f Q / (sigma_tr E). sigma_f: Gamow form (S = 197 MeV b) capped at 1.2 b, and flat 1.2 b; both
     ignore the real resonance shape, so the script also prints the cross-section needed for G_ion = 1:
     sigma_req = sigma_tr E / Q.
  2. Neutralising electrons (5 per boron) at temperature T_e drag the protons (Sivukhin / NRL, as in
     alpha_proton_avalanche.py). Electron gain G_e = n_B sigma_f Q / (dE/dx)_e for a proton of lab energy
     E (12/11) on boron at rest. Combined G = 1 / (1/G_ion + 1/G_e).
Densities cancel: every rate scales with density. Not included: bremsstrahlung from the electrons, beam
re-focusing efficiency (taken as 100 %), proton-proton and boron-boron scattering inside each beam. All omissions
favour fusion. Not UET-distinct. Note: Doc/NOTE_COLLIDING_BEAM_PB11_GAIN_2026-12-14.md.
"""
import math
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import alpha_proton_avalanche as av

E2_MEV_FM = 1.439964548          # e^2 / (4 pi eps0) in MeV fm
Q_MEV = 8.68

def sigma_tr_barn(e_cm_mev, lnl):
    b0 = 5 * E2_MEV_FM / (2 * e_cm_mev)               # fm
    return 4 * math.pi * b0 ** 2 * lnl / 100.0        # barn (1 b = 100 fm^2)

def g_ion(e_cm_mev, sig_b, lnl):
    return sig_b * Q_MEV / (sigma_tr_barn(e_cm_mev, lnl) * e_cm_mev)

def electron_drag(e_lab_kev, t_e_kev):
    """keV/cm on a proton from the 5 n_B electrons only (av.N_B boron density)."""
    v2 = 2 * e_lab_kev * av.KEV / av.M_P
    xs = av.M_E * v2 / (2 * t_e_kev * av.KEV)
    n_e = 5 * av.N_B
    return 4 * math.pi * n_e * av.E_CGS ** 4 * av.LNL / (av.M_E * v2) * (av.psi(xs) - av.M_E / av.M_P * xs * av.dpsi(xs)) / av.KEV

def g_e(e_cm_mev, sig_b, t_e_kev):
    e_lab = e_cm_mev * 12 / 11 * 1e3
    return av.N_B * sig_b * 1e-24 * Q_MEV * 1e3 / electron_drag(e_lab, t_e_kev)

if __name__ == "__main__":
    print(f"check: b0 at E_cm 1 MeV = {5*E2_MEV_FM/2:.2f} fm; sigma_tr scales as 1/E^2: "
          f"{sigma_tr_barn(0.5,10)/sigma_tr_barn(1.0,10):.3f} (expect 4)")
    print(f"check: electron drag with cold electrons (T_e 1e-3 keV) / Bethe-like 1/v^2 form ratio at two energies "
          f"{electron_drag(1000,1e-3)*1000/(electron_drag(500,1e-3)*500):.3f} (expect 1)")
    for lnl in (10.0, 20.0):
        print(f"\nlnL = {lnl:.0f}")
        print(" E_cm (MeV) | sigma_tr (b) | sigma needed for G_ion=1 (b) | G_ion Gamow-capped | G_ion 1.2 b | "
              "G total 1.2 b, T_e = 1 / 10 / 100 keV")
        for e in (0.3, 0.6, 1.0, 1.5, 2.0, 3.0):
            sg = av.sigma_gamow(e * 12 / 11 * 1e3) * 1e24
            st = sigma_tr_barn(e, lnl)
            tot = [1 / (1 / g_ion(e, 1.2, lnl) + 1 / g_e(e, 1.2, te)) for te in (1.0, 10.0, 100.0)]
            print(f"   {e:4.1f} | {st:7.2f} | {st*e/Q_MEV:6.3f} | {g_ion(e, sg, lnl):6.3f} | {g_ion(e, 1.2, lnl):6.3f} | "
                  + " / ".join(f"{g:.3f}" for g in tot))
