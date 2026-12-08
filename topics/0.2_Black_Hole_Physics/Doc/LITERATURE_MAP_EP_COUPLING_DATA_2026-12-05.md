# Field map: how fast do protons give heat to electrons behind a collisionless shock? (topic 0.2, 2026-12-05)

Why this map: waves WC1, WC2, WM1, WD1 and WH1 (`C_HOLE_WIND_COOLING` ... `C_HOLE_WIND_HEATED`) reduce "is the black
hole's wind burned (needed for sigma^4 in M-sigma) or kept?" to one rate: how fast heat moves from protons to electrons
after the shock. With Coulomb collisions only, the burned zone is 45-73 pc; WC2 found that half-way burning needs a rate
about 19 times Coulomb, and 90% needs about 224 times. The earlier map (`LITERATURE_MAP_ELECTRON_HEATING_2026-12-04.md`)
found no measured downstream rate. This map looks for measurements and kinetic simulations. Author chose it on
2026-12-05. Reading marks: [ตอน] = passages read, [บทคัดย่อ] = abstract only, [ความจำ] = AI recall.

## 1. Measurements behind galaxy-cluster merger shocks

Method used by all of them: X-ray electron temperature profile behind a shock of known Mach number, compared with
(a) "instant" equilibration and (b) adiabatic electron compression followed by Coulomb equilibration,
t_cc = 2.54e8 yr (T_e/1e8 K)^1.5 (n_e/1e-3 cm^-3)^-1 (Russell et al. 2022 eq. 5 [ตอน]).

| Cluster, shock | Mach | Result | Source |
|---|---|---|---|
| Bullet (1E0657-56), bow shock | 3.0 +- 0.4 | faster than Coulomb at 95% | Markevitch 2006 (astro-ph/0511345) [บทคัดย่อ] |
| Bullet, same shock, SZ + X-ray | 2.53 (+0.33 -0.25) | adiabatic (delayed) heating fits better; instant case in 2.4 sigma tension with X-ray Mach | Di Mascolo et al. 2019 (1907.07680) [บทคัดย่อ]; summary in Norseth et al. 2025 [ตอน] |
| A520, bow shock nose | 2.4 (+0.4 -0.2) | T_e above the Coulomb model at 95% in the 50 and 100 kpc bins; consistent with instant | Wang, Giacintucci & Markevitch 2018 (1802.03402) [ตอน] |
| A2146, bow shock (2 Ms Chandra) | 2.24 +- 0.09 | instant equilibration ruled out at 6 sigma (chi^2 = 46.6 for 4 dof); collisional timescale favoured; "cannot distinguish more modest electron heating" | Russell et al. 2022 (2204.05785) [ตอน]; also Russell et al. 2012 (1202.5320) [บทคัดย่อ] |
| A665 (NuSTAR) | 2.8 +- 0.7 | delayed equilibration favoured, t_eq = (4.0 +- 3.4) x 1e8 yr | Norseth et al. 2025 (2508.15138) [ตอน] |
| A1240, two shocks | ~1.4-1.5 | collisional favoured, neither model excluded | Sarkar et al. 2024, as summarized by Norseth et al. 2025 [ตอน] |

Reading: the one strong result (A2146, 6 sigma) and the newer ones favour Coulomb-rate equilibration; the two
faster-than-Coulomb results are at about 2 sigma, and the Bullet result was weakened by SZ data. Wang et al. 2018 say a
sample of M > 2.5 shocks is needed. These shocks are slow (~2000-4000 km/s), weak (M ~ 2-3) and high-beta
(Russell 2022: "low sonic Mach numbers and propagate through a high beta plasma").

## 2. Other measured plasmas

| Plasma | What is measured | Source |
|---|---|---|
| SNR blast wave DEM L71 | fast parts (700-1000 km/s) consistent with little equilibration at the front and Coulomb afterwards; slow parts allow full equilibration | Rakowski, Ghavamian & Hughes 2003 (astro-ph/0303069) [บทคัดย่อ] |
| Shocks (solar system, SNR) | minimal model plus heat exchange at the shock of about 5% (xi ~ 0.05) fits the data | Vink et al. 2015 (1407.4499) [บทคัดย่อ] |
| Solar wind, ion-ion | T_alpha/T_p is ordered by Coulomb "collisional age": near 1 when collisions are frequent, up to >4 when not | Maruca et al. 2013 (1311.5473); Gupta et al. 2026 (2608.10819) [บทคัดย่อ] |
| Solar wind, heating split | protons get ~60% of the heating inside 1 AU, ~80% by 5 AU | Cranmer et al. 2009 (0907.2650) [บทคัดย่อ] |
| Cen A lobe shock | if equilibration is Spitzer, T_e and T_p do not equilibrate within the lobe age; T_e then underestimates the shock | Kraft et al. 2007 (0706.4013) [บทคัดย่อ] |

The solar-wind data are about ion-ion and heating split, not a direct e-p transfer rate; they show Coulomb collisions
still control ion temperature ratios where collisions are rare.

## 3. Kinetic simulations and theory

| Work | Regime | Finding | Mark |
|---|---|---|---|
| Zhang et al. 2025 (2504.17774) | magnetized, quasi-parallel, Alfven Mach ~6 (counter-streaming ions), PIC and multi-fluid | faster-than-Coulomb exchange via resonances between electron whistler and ion MHD waves, T_e/T_i to order unity "after several" ion gyro-times behind the shock; with B = 0 the exchange is much weaker: "magnetization is a necessary condition" | [ตอน] |
| Zhdankin, Uzdensky & Kunz 2021 (2007.12050) | relativistic driven turbulence with inverse Compton cooling of electrons | "no evidence of a collisionless electron-ion thermal coupling mechanism strong enough to maintain T_i/T_e in a steady state"; T_i/T_e reaches ~1e3 | [ตอน] |
| Sironi & Narayan 2015; Sironi 2015 (1411.5685, 1411.6014) | compressing accretion-flow plasma, beta_i 5-30, T_e/T_p < 0.2 | ion cyclotron instability heats electrons; efficiency depends on beta, T_e/T_p, amplification rate | [บทคัดย่อ] |
| Ren, Blackman & Fong 2006 (astro-ph/0608041) | unmagnetized, ion temperature anisotropy | Weibel instability "cannot provide a faster-than-Coulomb" equilibration | [บทคัดย่อ] |
| Kawazura, Barnes & Schekochihin 2019 | Alfvenic turbulence | splits freshly dissipated energy (Q_i/Q_e rises with beta); it does not move existing proton heat | [ตอน], used in WC2 |
| Begelman & Chiueh 1988 | two-temperature accretion flows | proposed collective coupling driven by gradients | [บทคัดย่อ], from the earlier map |

## 4. Where the hole's shocked wind sits (AI estimates from WM1/WH1, not measured)

| Quantity | Cluster shocks | Hole's shocked wind |
|---|---|---|
| Shock speed | 2000-4000 km/s | ~0.15c = 45 000 km/s (WH1) |
| Sonic Mach | 2-3 | ~40 (WH1, cold fast wind) |
| Alfven Mach | large (beta ~ 100) [ความจำ] | ~12 from sigma_w = 0.0065 (WH1) |
| Post-shock beta | ~100 [ความจำ] | ~14 (WH1 through the WM1 jump) |
| Proton temperature | ~1e8 K | ~1e10-1e11 K |

AI inference: the hole's wind is between the two regimes. It is less magnetized than Zhang et al.'s runs (Alfven
Mach 12 vs ~6) and more magnetized than cluster shocks. If the Zhang mechanism works there, the exchange takes a few
ion gyro-times, which is seconds to hours for any field above ~1e-6 G. That is effectively instant on the 1e5-1e8 yr
flow times here, i.e. King's burned picture. [Corrected by ZR1, same day: the mechanism acts at the shock and gives
electrons at most about half the heat; the proton half still needs Coulomb, so it is not King's full picture.] If cluster shocks are the better guide, the rate is Coulomb, i.e. FGQ.
Nothing found measures or simulates a shock at Alfven Mach ~10-15, sonic Mach ~40 and T_p ~ 1e10-1e11 K. [Corrected the same day by LITERATURE_MAP_PERPENDICULAR_SHOCK_HEATING_2026-12-05.md: for the shock layer itself, Bohdan et al. 2020 simulate perpendicular shocks at 0.26c and Alfven Mach 23-69 (T_e/T_i 0.11-0.19); the downstream rate is still unmeasured.]

## 5. Data shape for any later card

- Cluster shocks: about six published temperature profiles, each 3-10 radial bins in figures (some values in text),
  with model curves. They test the field's coupling question, not a UET prediction: UET gives no coupling rate today.
- No dataset measures the e-p rate in an AGN wind. The indirect handle is still the X-ray inverse-Compton bump of a
  cooling shocked wind (Bourne & Nayakshin 2013, earlier map).

## 6. What is open

1. The e-p coupling rate at Alfven Mach ~10-15 and sonic Mach ~40. Zhang et al. say magnetization is necessary but
   ran a different regime; no measurement covers it.
2. Whether the cluster result (Coulomb at high beta, low Mach) carries over to stronger, more magnetized shocks.
3. Whether a dependence of the rate on Alfven Mach number or beta can be read from the simulations already published.

## 7. Link to the big picture

- MS1: sigma^4 needs a burned shell. WC1-WH1: both wind types are burned only as fast as protons give heat to
  electrons.
- This map: the best measurements (clusters) give Coulomb, which supports FGQ's "burned only near r_h". One kinetic
  study (Zhang 2025) gives instant exchange in magnetized shocks, which supports King. The hole's wind lies between
  them, so neither decides it.
- AI inference: the M-sigma question now hangs on a plasma-physics rate that the field has not measured for this
  regime. Agreement with either picture would not by itself favour UET; UET gains only if its frame gives the rate or
  the regime boundary.

Gain over existing methods: none. This map is reading only. It gathers the measured and simulated coupling results
in one place and shows that the hole's shocked wind sits outside all of them. No code, data or card.
