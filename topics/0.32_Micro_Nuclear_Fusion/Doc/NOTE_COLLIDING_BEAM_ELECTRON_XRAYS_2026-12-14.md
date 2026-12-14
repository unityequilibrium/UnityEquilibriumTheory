# Do the neutralising electrons' X-rays close the colliding-beam p-B11 route? (topic 0.32, 2026-12-14)

Question: the colliding-beam route was the nearest to the line (gain 0.88, 1.14x short) with 100 keV electrons,
but those electrons' X-rays were not counted. With X-rays counted, is there any electron temperature that gives a
gain above 1?

## Physics in words
Cold electrons drag the ions hard. Hot electrons drag less but radiate X-rays as they swerve past ions and each
other. One electron temperature balances the two; the question is whether the gain there reaches 1.

## Method
Script: `Code/03_Research/colliding_beam_electron_xrays.py`. All four powers are per unit volume and scale as
density squared, so density cancels.
- fusion n_p n_B sigma_f v Q;
- Coulomb scattering n_p n_B sigma_tr v E_cm (lnL 10);
- electron drag on the protons (Sivukhin / NRL);
- X-rays: relativistic e-i + e-e (Xie 2024).
Choices and limits:
- p:B = 1, so there are 6 electrons per boron [AI choice]. The previous wave counted 5, which is why its 100 keV
  value without X-rays was 0.88 and here it is 0.79.
- Flat 1.2 b, as before.
- Not included: drag on the boron beam, cyclotron radiation, re-focusing losses.
Check: without electrons the ion-only gain matches the previous script exactly (1.279 at 2 MeV).

## Numbers (E_cm 3 MeV, the best energy here)

| T_e (keV) | gain without X-rays | gain with X-rays | X-ray share of loss |
|---|---|---|---|
| 10 | 0.046 | 0.045 | 0.00 |
| 30 | 0.20 | 0.20 | 0.03 |
| 100 | 0.79 | 0.65 | 0.18 |
| 300 | 1.50 | 0.67 | 0.55 |

A fine scan over E_cm 0.6-3.0 MeV and T_e 20-500 keV gives a best gain of 0.78, at E_cm 3.0 MeV and T_e 180 keV.

## What it means
- Without X-rays, electrons at 300 keV would let the gain pass 1 (1.50). With X-rays, the electron temperature that
  would help most is the one that radiates most, and the best gain is 0.78.
- The colliding-beam shortfall grows from 1.14 to about 1.3, still with a flat 1.2 b and no cyclotron or
  re-focusing loss.
- This is the same wall as the thermal route: whatever keeps electrons from draining the ions makes them radiate.
  AI reading.

## Status
Sandbox, no claim. Not UET-distinct; agrees with Rider 1995 [recall].
