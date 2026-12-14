# Can p-B11 beams fuse faster than Coulomb scattering spoils them? (topic 0.32, 2026-12-14)

Question: if protons and boron nuclei are kept as beams moving towards each other (colliding beams, IEC) instead of
a thermal plasma, does each fusion return more energy than the device spends keeping the beams ordered?

## Physics in words
- A beam device needs no thermal plasma, which suits a small machine.
- Every close pass of two ions is far more likely to deflect them a little than to fuse them. Many small
  deflections turn the ordered beam motion into random motion, and the device must spend energy to restore the beams.
- The electrons needed to neutralise the charge also drag the ions.
- So the gain per fusion is a race between the fusion cross-section and the Coulomb scattering cross-section, plus
  the electron drag.

## Method
Script: `Code/03_Research/colliding_beam_pb11_gain.py` (reuses alpha_proton_avalanche.py).
- Ion-ion part (after Rider 1995 [recall]). Momentum-transfer cross-section sigma_tr = 4 pi b0^2 lnL, with
  b0 = Z_p Z_B e^2 / (4 pi eps0 2 E_cm) [AI choice of this standard form].
  - Each randomisation costs about E_cm; each fusion gives 8.68 MeV.
  - G_ion = sigma_f Q / (sigma_tr E_cm).
  - The cross-section needed for G_ion = 1 is also printed: sigma_req = sigma_tr E_cm / Q.
- Electron part: Sivukhin drag from 5 electrons per boron at T_e, G_e = n_B sigma_f Q / (dE/dx)_e.
- Combined: G = 1 / (1/G_ion + 1/G_e).
- Densities cancel.
- Not included: electron bremsstrahlung, re-focusing losses (100 % efficiency assumed), and scattering inside each
  beam. Every omission favours fusion.

## Numbers (lnL = 10; at lnL = 20 the ion part halves)

| E_cm (MeV) | sigma_tr (b) | sigma needed for G_ion = 1 (b) | G_ion with 1.2 b | G with electrons at 1 / 10 / 100 keV |
|---|---|---|---|---|
| 0.6 | 45 | 3.1 | 0.38 | 0.004 / 0.09 / 0.35 |
| 1.0 | 16 | 1.9 | 0.64 | 0.004 / 0.08 / 0.52 |
| 2.0 | 4.1 | 0.94 | 1.28 | 0.004 / 0.06 / 0.78 |
| 3.0 | 1.8 | 0.63 | 1.92 | 0.004 / 0.05 / 0.88 |

## What it means
- At the 675 keV resonance (E_cm 0.62 MeV), fusion would need 3.1 b to beat scattering. The resonance peak is about
  1.2 b [recall], so G_ion is about 0.4.
- Ions alone could pass 1 only at E_cm of 2 MeV or more, and only if the cross-section there is at least 0.6-0.9 b.
  The flat 1.2 b used here is the peak value carried to all energies; the real value above 1 MeV is needed from a
  measured source (for example Sikora and Weller 2016 [recall]; not in the repository, and a download needs
  permission).
- Neutralising electrons decide it. Cold electrons (1 keV) drop G to 0.004. Even 100 keV electrons, which would
  themselves radiate X-rays not counted here, keep G at or below 0.88 in every case.
- So beam devices, the route that best suits a small machine, still do not return the energy they spend on
  p-B11 under these favourable assumptions. AI reading; the real cross-section above 1 MeV could only lower G.

## Status
Sandbox, no claim. Not UET-distinct: Coulomb scattering and plasma drag. Agrees with Rider 1995 [recall].
