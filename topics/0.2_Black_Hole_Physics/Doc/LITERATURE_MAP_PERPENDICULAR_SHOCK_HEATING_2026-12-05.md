# Field map: how much heat do electrons get at a fast perpendicular shock? (topic 0.2, 2026-12-05)

Question (owner's choice "Perpendicular heating", after ZR1): ZR1 found that the hole wind's reverse shock is
perpendicular (field tilt 4.5e-4 at r_h), so the quasi-parallel resonance of Zhang et al. 2025 probably has no drive
there. What share of the shock heat do electrons get at a perpendicular shock in this regime? In ZR1's terms this is
q, the electron share at the shock: q = (T_e/T_i)/(1 + T_e/T_i). ZR1 bracketed the burned share between q ~ 0 (Coulomb
only) and q = 1/2 (equal at the shock).

Reading marks: [ตอน] passages read, [บทคัดย่อ] abstract only, [ความจำ] AI recall. Nothing was downloaded.
Earlier maps already list Ghavamian et al. 2013, Vanthieghem et al. 2024, Tran & Sironi 2023, Vink et al. 2015 and the
cluster data; they are not repeated here.

## 1. The regime to match (AI estimates from WH1, not measured)

| Quantity | Hole's reverse shock | How it was obtained |
|---|---|---|
| Shock speed | ~0.15c | WH1 wind speed at r_h |
| Sonic Mach M_s | ~43 | WH1 |
| Alfven Mach M_A | ~12 | from sigma_w = 0.0065 (coupling map) |
| Upstream beta | ~0.1 | AI estimate beta ~ (M_A/M_s)^2 for a cold fast wind; not computed in code |
| Downstream beta | ~14 | WH1 through the WM1 jump |
| Field angle | ~90 deg | ZR1 tilt 4.5e-4 |

## 2. Simulations of perpendicular shocks

| Source | Regime | Electron result |
|---|---|---|
| Bohdan, Pohl, Niemiec et al. 2020 (arXiv 2008.05920) [ตอน] | PIC 2D, perpendicular, v_sh = 0.263c, M_A = 22.6-68.7, beta_e = 5e-4 and 0.5, m_i/m_e = 50-400 | downstream T_e/T_i = 0.11-0.19 (their Table 2); model with real mass ratio gives 0.09-0.25 for M_A > 20, "independent of the shock velocity" for 20 < M_A < 100; main heater is the shock potential acting along Weibel-tangled field |
| Raymond et al. 2023 (arXiv 2303.08849) sec. II [ตอน] | summary of perpendicular PIC (Tran & Sironi 2020; Bohdan 2020; Tsiolis) at beta ~ 1 | T_e/T_p drops from 1 to 0.1-0.2 at M_A = 10, then rises from ~0.1 at M_A = 20 to 0.2 at M_A = 100, perhaps 0.3 above; mass ratio matters little once m_i/m_e > 100 |
| Tran & Sironi 2020 (arXiv 2002.11132) [บทคัดย่อ] | PIC 2D, perpendicular, M_ms = 1-10, beta_p <= 4 | T_e/T_i falls from 1 to 0.1 as M_ms rises |
| Guo, Sironi & Narayan 2017-18 (arXiv 1710.07648, 1712.03239) [บทคัดย่อ]; values via Raymond 2023 [ตอน] | PIC 2D, perpendicular, high beta 4-32, M_s = 2-5 | T_e/T_p ~ 0.8 at M_s = 2 to ~0.25 at M_s = 5; independent of beta in that range |
| Sironi & Tran 2024 (arXiv 2402.13317) [บทคัดย่อ] | PIC, trans-relativistic perpendicular, beta 1-8, M_s 1-5 | super-adiabatic heating T_e2/T_e2,ad - 1 = 0.0016 M_s^3.6; fit range ends at M_s ~ 6 |
| Kato & Takabe 2010 (arXiv 1008.0265) [บทคัดย่อ] | PIC 2D, perpendicular, weakly magnetized, M_A = 130 | T_e/T_i ~ 0.3-0.4, Weibel filaments |
| Matsukiyo 2010 (arXiv 1003.2287) [บทคัดย่อ] | PIC + model, quasi-perpendicular | heating by Buneman instability rises with Mach; a critical Mach of "a few tens" for a steep rise |

## 3. Measurements

| Source | Shocks | Result |
|---|---|---|
| Wilson et al., as summarized by Raymond 2023 sec. III [ตอน] | 52 interplanetary shocks (Wind) | large scatter; mean T_e/T_p ~ 1 at low Mach, ~0.05 near M ~ 10, ~0.4 near M ~ 40; little dependence on beta or obliquity |
| Saturn's bow shock (Cassini), compared in Bohdan 2020 fig. 3 [ตอน] | M_A > 20, theta_Bn 55-80 deg, beta ~ 0.1 | most points within the 0.09-0.25 model band, two below |
| SNR Balmer shocks, Raymond 2023 [ตอน] | fast SNR shocks (Mach poorly known) | T_e/T_p declines to ~0.05 at M ~ 300; disagrees with PIC and solar wind; open |
| NIF laser shock, Raymond 2023 [ตอน] | M ~ 12, M_A ~ 400 | Z T_e/T_i = 0.15-0.75 (carbon), consistent with PIC 0.1-0.4 |
| Vink et al. 2015 (arXiv 1407.4499) [ตอน] | jump-condition minimum | T_e/T_i -> m_e/m_i above M_s ~ 60 without extra heating; data above M ~ 10 need about 5-10% ion-to-electron heat exchange at the shock |

## 4. What this gives for the hole's shock (AI inference)

- Speed and field angle are close to Bohdan 2020 (0.26c, perpendicular). M_A ~ 12 lies between Tran & Sironi
  (M_ms <= 10) and Bohdan (M_A >= 22.6); in both, T_e/T_i ~ 0.1-0.2 at the edges.
- Read value: T_e/T_i ~ 0.1-0.2 at the shock, wider band 0.05-0.4 if the solar-wind scatter is included.
  That is q ~ 0.09-0.17 (band 0.05-0.29). This is a reading of published numbers, not a computation.
- So the shock itself sits between ZR1's two cases: well above Coulomb-only (q ~ m_e/m_p), well below equal heating.
  Burned shares for these q have not been computed; ZR1's code takes q as input and can give them.
- Correction to the coupling map (2026-12-05, sec. 4): "nothing found simulates a shock at Alfven Mach ~10-15, sonic
  Mach ~40" was too strong for the shock layer itself. Bohdan 2020 is close in speed, angle and Mach. What stays
  unmeasured is the downstream proton-to-electron rate after the shock, which these papers do not give.

## 5. Limits

- Downstream beta ~ 14 here vs ~1 in Bohdan; Guo et al. find no beta dependence for 4-32 at low Mach. AI inference that
  beta does not shift the band much; not checked at high Mach.
- Shocked electrons here are mildly relativistic (theta_e ~ 0.1-0.5 for q ~ 0.1-0.2, AI estimate from ZR1's theta_e ~ 4 at
  q = 1/2 scaled by q); Bohdan's electrons reach k T_e / m_e c^2 ~ 0.1-0.8, so this is covered.
- The PIC numbers are immediately behind the shock (tens of ion skin depths); they say nothing about later exchange.
- SNR Balmer data disagree with PIC by a factor up to ~4 at high Mach; the cause is open (Raymond 2023).

## 6. Data shape (digits not used)

- Bohdan 2020 Table 2: 12 runs, T_e/T_i with errors, in a table.
- Wilson et al.: 52 shocks, many distributions; only the summary curve was read here.
- Saturn bow shock: a handful of points in a figure.

## 7. Link to the big picture

- MS1 needs a burned shell for sigma^4. WC1-WH1: burning is limited by heat reaching electrons. ZR1: the reverse shock
  is perpendicular and the quasi-parallel resonance likely does not act.
- This map: perpendicular shocks in this speed range still give electrons ~10-20% of the proton temperature at once.
  That narrows ZR1's bracket on the electron half; the proton half after the shock still needs Coulomb (FGQ) or an
  unmeasured faster channel.
- Agreement of a burned share with either King or FGQ would not by itself favour UET; UET gains only if its frame fixes
  the rate or the regime boundary.

Gain over existing methods: none yet. This is reading only. It places the hole's reverse shock inside the range that
perpendicular PIC and in-situ shocks cover, which the earlier map said was missing.
