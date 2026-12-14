# Can a small D-He3 device hold its 14.7 MeV protons and channel their energy? (topic 0.32, 2026-12-14)

Question: does the floor device hold its fusion protons long enough to heat the plasma, and what wave would channel
their energy to ions?

## Physics in words
- A 14.7 MeV proton gyrates at twice the deuteron frequency; the alpha at the deuteron frequency. A channeling wave
  resonant with the products therefore sits on a deuteron harmonic, where deuterons can absorb it.
- The wave takes energy and moves the product outward together (Fisch and Rax 1992 [recall]). Removing all its energy
  between the centre and the edge sets the wave's azimuthal wavelength.
- Ion Bernstein waves are absorbed by thermal ions at wavelengths of a few thermal ion gyroradii.
- A product born near the wall can hit it on its first orbit and heat nothing.

## Method
Script: `Code/03_Research/proton_orbit_channeling_dhe3.py`. Choices [AI]:
- infinite cylinder; birth profile (1 - x^2)^2; isotropic pitch; vacuum field (optimistic at beta 0.5);
- a product is captured if its first gyro-orbit stays inside;
- lost products heat nothing;
- plasma energy in a cylinder of length 2a.
`dhe3_two_temperature.py` gains a `capture` factor (default 1; earlier outputs unchanged).

Checks:
- worst-case capture at 3 gyroradii matches the closed form (0.2975 vs 0.2977);
- capture tends to 1 at large radius;
- alpha gyroradius 2.73 cm as before.

## Numbers
- Frequencies at 10 T: proton 152 MHz, alpha 77 MHz, D 76 MHz, He3 102 MHz.
  - Proton / D = 1.999; alpha / D = 1.007.
  - The frequencies double at 20 T.
- Wavelengths and timing at 10 T (halved at 20 T):
  - Ion Bernstein wavelength about 2 pi rho_D = 2.7 cm, which fits 6 times across the 17 cm floor radius.
  - The azimuthal wavelength that removes all proton energy over 11 cm is 8.7 cm (mode number about 12); for the
    alpha it is 1.7 cm.
  - Proton slowing time is 0.49 s at 10 T, about 7.5e7 gyrations, so there is ample time for a wave to act.
- First-orbit capture (the same at any B for a given number of gyroradii):

| radius / proton gyroradius | protons kept | alphas kept | product energy kept |
|---|---|---|---|
| 3 | 0.79 | 0.96 | 0.83 |
| 4 | 0.89 | 0.98 | 0.91 |
| 6 | 0.96 | 0.99 | 0.97 |
| 8 | 0.98 | 1.00 | 0.99 |
| 12 | 0.99 | 1.00 | 1.00 |

- Two-temperature balance with that loss, at 10 T, beta 0.5 and R 0.9:

| radius | eta | n_i tau_E | chi allowed (m^2/s) | plasma energy (MJ) |
|---|---|---|---|---|
| 0.17 m (3 gyroradii) | 0 | 2.1e21 | 0.010 | 0.9 |
| 0.17 m (3 gyroradii) | 0.5 | 9.8e20 | 0.019 | 0.9 |
| 0.33 m (6 gyroradii) | 0 | 1.2e21 | 0.068 | 6.9 |
| 0.33 m (6 gyroradii) | 0.5 | 6.4e20 | 0.11 | 6.9 |
| 0.66 m (12 gyroradii) | 0 | 9.8e20 | 0.29 | 55 |
| 0.66 m (12 gyroradii) | 0.5 | 5.7e20 | 0.47 | 55 |

- At a fixed number of gyroradii the allowed chi does not depend on B: radius goes as 1/B and density as B^2. At 20 T
  the radii halve and the plasma energy halves (scaling, not run).

## What it means
- The earlier 3-gyroradius floor loses 17 % of the product energy on the first orbit. That makes it 1.6 times harder
  (eta 0) than the previous wave assumed.
- Size trades steeply against confinement. Doubling the radius from 3 to 6 gyroradii relaxes the allowed chi 6-7
  times. At 12 gyroradii (66 cm at 10 T, 33 cm at 20 T) the allowed chi of 0.3-0.5 m^2/s is within the range of
  today's best tokamak ion confinement [recall].
- So "small and clean" has a concrete price. A D-He3 plasma about 0.3-0.7 m across at 10-20 T, at beta 0.5, with a
  reflecting wall, would need only the confinement the field already reaches [recall]. Smaller than that needs
  confinement better than any yet shown.
- Channeling wave scales fit inside the device. The proton and alpha resonances fall on deuteron harmonics. No
  channeling study for 14.7 MeV protons exists (field map), so this is a reading of scales, not a design.

## Status
Sandbox, no claim. Not UET-distinct.
