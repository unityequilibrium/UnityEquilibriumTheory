# Can a small D-He3 plasma run with electrons colder than ions? (topic 0.32, 2026-12-14)

Question: X-ray and cyclotron losses come from electrons, while fusion comes from ions. Does the floor device from
NOTE_DHE3_CYCLOTRON_2026-12-14.md settle with T_e < T_i by itself, and what would forcing it gain?

## Physics in words
- A fast ion slows on electrons when it moves faster than a critical speed, and on ions below it.
- The 14.7 MeV proton is far above its critical energy, so most D-He3 product energy goes to electrons.
- The electrons radiate part of that energy and pass the rest to the ions by collisions. Passing heat that way needs
  T_e near or above T_i, so the plasma does not cool its own electrons much.
- A cold-electron mode needs product energy put into the ions directly, for example by waves ("alpha channeling",
  Fisch and Rax 1992 [recall]). The best case tested here sends all charged product energy to the ions.

## Method
Script: `Code/03_Research/dhe3_two_temperature.py`.
- Ion share of product energy: Stix 1972 critical energy and slowing integral [recall].
- Electron-ion heat exchange: NRL Formulary rate, lnL 20 [recall].
- Fusion at T_i; X-rays and cyclotron at T_e (Cai et al. 2022 eq. 30, as in the previous wave).
- Same tau_E for ions and electrons [AI choice].
- Floor device: 10 T, beta 0.5, R 0.9, radius 0.166 m. Since the previous wave showed no B dependence there, 20 T
  gives the same ratios.
- Checks:
  - D-T alpha critical energy 32.9 T_e (the field quotes about 33 [recall]);
  - G(0) = 1;
  - the two NRL rate forms agree within 2.5 %;
  - forcing T_e = T_i returns the previous 1.79e21 exactly.

## Numbers (floor device)
| T_i (keV) | ion share at T_e = T_i | one temperature n_i tau_E | self-consistent T_e, n_i tau_E | all products to ions: T_e, n_i tau_E |
|---|---|---|---|---|
| 50 | 0.18 | 1.9e21 | 49.6, 1.8e21 | 38.8, 1.1e21 |
| 60 | 0.20 | 1.5e21 | 58.7, 1.4e21 | 42.6, 7.3e20 |
| 70 | 0.22 | 1.8e21 | 66.4, 1.3e21 | 45.8, 5.8e20 |
| 100 | 0.26 | none | 80.8, 1.9e21 | 54.0, 4.7e20 |

- Self-consistent: only 20-26 % of product energy reaches ions directly. T_e settles just 1-20 % below T_i. The best
  n_i tau_E is 1.3e21 at 70 keV, 14 % better than one temperature. Allowed chi is 0.015 m^2/s, unchanged.
- All products to ions: T_e falls to about half of T_i, and n_i tau_E falls to 4.7e20 at 100 keV. That is 3.3 times
  easier and below even the no-cyclotron value of 7.0e20. Allowed chi rises to 0.040 m^2/s, 2.7 times looser.

## What it means
- The plasma does not cool its own electrons. That is set by slowing-down physics, not by a choice.
- Sending product energy straight to the ions is worth a factor of about 3 in n tau_E and in heat confinement. For a
  small clean device it is the largest single lever found in these waves.
- Whether it can be done in a small high-beta plasma, and at what share, is the open question. The 100 % used here
  is an upper bound [AI choice], not a design.

## Status
Sandbox, no claim. Not UET-distinct: Stix slowing down, NRL exchange, two-temperature power balance.
