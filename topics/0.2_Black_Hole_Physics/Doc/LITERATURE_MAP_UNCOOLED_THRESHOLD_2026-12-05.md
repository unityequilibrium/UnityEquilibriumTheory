# Field note: the M-sigma threshold when the shocked wind is not cooled (2026-12-05)

> Topic 0.2 · Claude, after the author chose "Derive own threshold" · reading only, no calculation, nothing downloaded
> [passages] = passages read; [abstract] = abstract only; [recall] = AI memory, not opened

## What the field already has

| Source | What it says | Read |
|---|---|---|
| King 2010, 0911.1639 | Momentum-driven (cooled) threshold M_sigma = f_g(1-f_g) kappa sigma^4/(pi G^2) (eq. 27). If the shock does not cool, energy driving gives M(energy) = (2 sigma/(eta c)) M_sigma ~ 3e6 M_sun sigma_200^5 (eq. 30), "well below the observed relation". | [passages] |
| Faucher-Giguere & Quataert 2012, 1204.2547 | Two-temperature shocked wind: Compton cooling acts only on electrons, Coulomb exchange is slow, so fast winds (v_in >~ 1e4 km/s) are energy-conserving; same T_e/T_p equations as WC2 (their eqs. 12-13, start T_e = (m_e/m_p) T_p). | [passages] |
| Bourne & Nayakshin 2013, 1306.2636 | No one-temperature inverse-Compton feature seen in AGN X-ray spectra; UFOs energy-driven outside the central few pc. | [abstract] |
| Zubovas & Nayakshin 2014, 1403.3933 | "At first glance ... very troubling": energy driving at the centre gives a much lower hole mass. Fix: non-spherical gas lets bubble energy leak; force on the dense shell ~ lambda L/c, so the threshold returns to ~King's M_sigma. Nayakshin 2013 reaches the same with clumps. | [passages] |
| Tartenas, Zubovas & Skuodas 2025, 2511.15380 | Turbulent multi-phase simulations: energy escapes through low-density channels, dense gas feels almost only the wind momentum; growth self-regulates near 0.7 L_Edd, i.e. ~0.7 M_sigma, rising by a few over episodes. Notes the two-temperature cooling radius is < 1 pc (FGQ). | [passages] |
| King, Zubovas & Power 2011, 1104.3682 | One-temperature Compton cooling keeps the flow momentum-driven to ~1 kpc (cooling radius ~0.5 kpc). | [abstract] |
| Begelman & Nath 2005; McQuillin & McLaughlin 2012 | Other routes to sigma^4 (switch radius; escape needs ~3x King's mass). | [abstract] |

## Where our chain sits

- ZR1 with PIC q = 0.09-0.17 (`ZR1_BURNED_SHARE_PIC_Q_2026-12-05.md`): mostly burned inside ~23-25 pc, mostly kept beyond ~100 pc.
  This is the field's two-temperature conclusion (FGQ), with a larger burned zone than FGQ's < 1 pc; the difference comes from the set-up (WH1 wind density, flow time r/sigma), not yet checked against FGQ's parameters.
- So in a smooth sphere our chain meets the same problem the field met: the shell beyond ~100 pc is pushed by kept heat, and the threshold falls towards King's eq. 30, far below the data.
- The field's answer is geometry (leaky or clumpy gas), an added assumption outside UET's equations so far.

## The question a derivation can answer

With the burned share b(r) from ZR1, what hole mass lets the shell escape a smooth isothermal bulge (between King's M_sigma at b = 1 and eq. 30 at b = 0), and how much leakage (lambda) is needed to bring it back to M_sigma?
Gain if it only matches the field: one set of equations (WC2 -> ZR1 -> shell) from shock to kpc instead of separate assumptions. No UET-distinct number is expected from this step.
