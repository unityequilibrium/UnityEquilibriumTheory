# Field map: how much gas do cavities lift? (eta_lift, 2026-12-08)

Why: the SF1 ceiling s < 5/8 eta_lift - f is loose while eta_lift is only bounded by 1
(`Doc/PROPOSAL_SF1_STAR_CEILING_CARD_2026-12-08.md`). In UET's loop (CV1, LD1) the quantity that matters is the
lifted share of the cooling rate, eps = Mdot_lifted / Mdot_cool = 5/8 eta_lift. This map lists what the field has
measured. Author asked: "หาข้อมูล η_lift ก่อน" (chat, 2026-12-08). Sources: [abstract] = abstract read 2026-12-08
(research index); [recall] = memory. No data downloaded.

## What the field measures (three different quantities)

| quantity | what it is | sources | numbers [abstract] | fit to eps |
|---|---|---|---|---|
| hot uplifted gas, as a rate | metal-rich X-ray gas along the cavity axes; mass over uplift time | Kirkpatrick & McNamara 2015 (1507.05973): 29 clusters with cavities, uplift seen in 16; Kirkpatrick et al. 2009, 2011 (Hydra A; 10 clusters) | outflow rates tens of Msun/yr, >100 in the strongest; **10-20 % of the cooling rates**; ~15 % of cavity work goes into lifting | closest: a rate per cooling rate, as eps. 10-20 % gives eta_lift = 0.16-0.32 |
| hot gas displaced vs molecular gas | cavity-displaced hot mass against CO mass | Tamhane, McNamara & Nulsen 2026 (2609.26967): 24 clusters | molecular mass scales about linearly with the largest displaced mass; reservoirs match in several systems if 50 % of the displaced gas is lifted and cools; others hold excess molecular gas (many cycles or other routes) | indirect: a stock, built over several outbursts, not a rate |
| molecular filaments behind bubbles | CO mass and velocity along filaments | Russell et al. 2017 A1795 (1708.08935), 2016 Phoenix (1611.00017), 2019 twelve BCGs (1902.09227); McNamara et al. 2014 A1835 (1309.0013); Tremblay et al. 2018 A2597 (1808.00473); Olivares et al. 2019 (1902.09164) | filaments 1e8-1e10 Msun; in A1795 lifting the clouds themselves would need infeasible coupling and twice the bubble's power, so the clouds likely condensed in situ from lifted hot gas | shape only: confirms lifting then condensing, not the lifted share |
| low-mass system | rims lifted by bubbles | Su et al. 2017 NGC 1399 (1708.08553); Gendron-Marsolais et al. 2017 NGC 4472 (1710.04235) | NGC 1399: lifted mass comparable to what would cool (eps ~ 1); NGC 4472: lifting uses a large share of the outburst energy | single systems |
| simulation | Darwin drift behind a bubble | Duan & Guo 2018 (1805.02689) | trailing outflow ~1e10 Msun, ~100 Msun/yr for 100 Myr | model, not data |

## Rival pictures the field uses

- Stimulated feedback / uplift: clouds condense where t_cool / t_I < 1 for gas lifted by bubbles; the 5e8 yr cooling
  time threshold comes from how high bubbles can lift low-entropy gas (McNamara et al. 2016, 1604.04629 [abstract]).
  Its authors find the precipitation trigger min t_cool/t_ff < 10 inconsistent with observation.
- Precipitation / chaotic cold accretion (Voit et al. 2015; Gaspari et al. 2013 [recall]). UET's loop (LD1, CV1)
  uses both: uplift sets the condensing share, the floor is in t_cool/t_ff.

## What this means for SF1 (inference, not a test)

- With eps = 0.10-0.20 (Kirkpatrick & McNamara 2015), the ceiling is s < eps - f = 10-20 % instead of 62 %.
  Against the McDonald et al. 2018 distribution (1.4 %, 0.52 dex [abstract]) that is +1.6 to +2.2 sigma: a few per
  cent of systems could lie above it, so a card could fail.
- Sharper still: system by system, s_i < eps_i - f for clusters in both Kirkpatrick & McNamara 2015 and McDonald
  et al. 2018 (overlap unknown until the tables are opened; both are Chandra cool-core samples, so likely 10-20).
- Caveats: hot outflow rates depend on the assumed uplift time and on the iron excess per mass (model); the
  lifted gas is averaged over a cavity age (~1e8 yr) while SFR is averaged over 1e7-1e8 yr; molecular stocks
  build over many cycles and are not eps.

## Data shape (digits not opened)

- Kirkpatrick & McNamara 2015: 29 clusters, 16 with uplift; per-cluster table of iron radius, outflow mass and rate
  expected [recall], to be confirmed. arXiv 1507.05973 (TeX source or PDF).
- Tamhane, McNamara & Nulsen 2026: 24 clusters; displaced and molecular masses per cluster expected; arXiv 2609.26967.
- McDonald et al. 2018: 107 systems, 6 tables [abstract]; arXiv 1803.04972.
