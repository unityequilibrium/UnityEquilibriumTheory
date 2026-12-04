# Field map: do electrons share the heat behind a fast shock? (topic 0.2, 2026-12-04)

Why this map: wave WC1 (`C_HOLE_WIND_COOLING`) found that the answer to "where is the black hole's wind burned?"
turns on one physical question. If electrons stay as hot as protons, the wind is burned out to ~885 pc (King 2003),
about 26 times the hole's sphere of influence. If heat reaches electrons only by Coulomb collisions, it is burned only
to ~33 pc, about the sphere itself (Faucher-Giguere & Quataert 2012, FGQ). Author chose this map on 2026-12-04.
Reading marks: [ตอน] = passages read, [บทคัดย่อ] = abstract only, [ความจำ] = AI recall.

## 1. Two separate questions

The field splits electron heating into two parts, and WC1 needs them apart:

| Part | What it means | What decides WC1 |
|---|---|---|
| A. At the shock | how much heat electrons get in the shock layer (T_e/T_p just behind it) | little (see section 4) |
| B. Downstream | how fast heat moves from protons to electrons afterwards, over ~1e8 yr | this decides R_C |

FGQ say this themselves [ตอน, sec. 2.2]: the effective proton cooling time "is not sensitive to the initial electron
temperature, as long as Coulomb collisions dominate past the shock".

## 2. Part A: heating at the shock

| Source | Kind | Finding |
|---|---|---|
| Ghavamian, Schwartz, Mitchell et al. 2013 (arXiv 1305.6617) [ตอน] | review of SNR Balmer shocks, solar wind, clusters | T_e/T_p = 1 below 400 km/s and ~ (400 km/s / V_s)^2 above; for solar wind ~ 1/V_s |
| same, sec. 3.5 [ตอน] | caveat | whether the Balmer result holds in fully ionized shocks, or with strong cosmic-ray acceleration, "remains unsettled" |
| Vanthieghem, Tsiolis, Spitkovsky et al. 2024 (arXiv 2405.09618) [ตอน] | theory + PIC, unmagnetized high-Mach shock, u = 0.075c, m_i/m_e = 49 | Weibel microturbulence heats electrons to T_e/T_i ~ 0.3-0.5 |
| Tran & Sironi 2023 (arXiv 2308.16462) [บทคัดย่อ] | PIC, low-beta, M_ms = 1-4 | electron heating set by a parallel potential jump ~ 0.1-0.2 of the ion kinetic energy; weaker at the real mass ratio |

The AGN wind shock (v_in ~ 0.1c, i.e. ~30,000 km/s) lies far outside the Balmer sample (up to a few thousand km/s).
Extrapolating the (400/V)^2 law gives ~2e-4, below m_e/m_p. The PIC work at u = 0.075c gives ~0.3-0.5.
The two disagree by about three orders of magnitude, and neither was measured at this speed in fully ionized gas.

## 3. Part B: downstream coupling

| Source | Kind | Finding |
|---|---|---|
| FGQ 2012 [ตอน] | assumption | Coulomb collisions only after the shock (Spitzer t_ei, their eq. 7); they point to SNR and solar-wind T_p/T_e ~ 10 as support |
| King & Pounds 2015 review, sec. 4.2 (NED copy) [ตอน] | King's reply | "many processes other than direct Coulomb collisions may rapidly equilibrate" T_e and T_i; FGQ's solar-wind limit is "an area of considerable physical uncertainty"; they do not name a mechanism or give a rate |
| Kawazura, Barnes & Schekochihin 2019 (PNAS, arXiv 1807.07702) [บทคัดย่อ] | gyrokinetic turbulence | collisionless turbulence pushes the species apart. Ion-to-electron heating ratio goes from ~0.05 (beta_i = 0.1) to >= 30 (beta_i >= 10); ions end hotter at high beta |
| Quataert-type hot accretion flows [ความจำ] | analogue | the same two-temperature question, long debated; electron heating fraction is a free parameter in black-hole image models |

No source found here gives a downstream collisionless equilibration rate.
For King's picture, it would need to be faster than Coulomb by about t_p,cool / t_Comp ~ 50 (WC1 numbers at 1 kpc, 1e46 erg/s).

## 4. A check with the WC1 code (not a new wave)

I integrated FGQ eqs. (12)-(13) with stronger heating at the shock (L = 1e46, R = 1 kpc, v_s = 1000, v_in = 30,000 km/s).
The protons' half-cooling time comes out as:

| T_e/T_p at the shock | proton half-cooling time |
|---|---|
| m_e/m_p | 6.8e8 yr |
| 0.1 | 8.0e8 yr |
| 0.5 | 1.0e9 yr |
| 1.0 | 1.1e9 yr |

Hotter electrons at the shock make the protons cool more slowly, because t_ei grows as T_e^(3/2).
So Part A cannot rescue King's one-temperature burning; only Part B can.

## 5. Data that could decide

| Data | Status | Source |
|---|---|---|
| Inverse Compton X-ray bump from a cooling shocked wind | 1T bump (mid-to-high-energy X-rays) not seen in current AGN; 2T bump (soft X-rays) not excluded and may be part of the soft excess | Bourne & Nayakshin 2013 (arXiv 1306.2636) [บทคัดย่อ] |
| Same, King's reply | UFO coverage too sparse to rule out cooling shocks | King & Pounds 2015 sec. 4.2 [ตอน] |
| NGC 4051: recombination timescales matched to a cooling time at R ~ 1e17 cm | evidence for cooling very close to the hole (~0.03 pc), inside r_h under either picture | King & Pounds 2015 [ตอน] |
| Galaxy-scale outflow momentum boost P_dot / (L/c) ~ 2-30 | favours energy-driven (kept) flows on kpc scales | FGQ 2012 sec. 1 and 3.4 [ตอน] |
| Direct T_e/T_p in fully ionized shocks above ~5000 km/s | asked for by Ghavamian et al. 2013; none found here | — |

## 6. What is open

1. Downstream e-p coupling in a ~1e9-1e10 K, weakly magnetized shocked wind: Coulomb only, or much faster?
   No rate found in any source here.
2. Plasma beta of the shocked wind: it sets the sign of turbulent heating (Kawazura 2019), and no source here gives it.
3. Whether the momentum-boost data separate "cooled inside r_h, kept outside" (FGQ) from "cooled to ~1 kpc, then kept" (King).
   Both predict kept flows on kpc scales.

## 7. Link to the big picture

- MS1: sigma^4 needs a cooled (burned) shell.
- WC1: whether that shell has room in the galaxy depends on Part B.
- This map: Part B is unmeasured and unmodelled for this plasma. The data that exist (no 1T X-ray bump, kpc momentum
  boosts) lean towards FGQ but do not decide.
- If FGQ holds, sigma^4 from the cooled shell must be set near r_h. The M-sigma relation would then be decided where the
  hole's and the galaxy's gravity meet, which is a different statement from King's.
- AI inference: the author's "energy flowing through" image (behaviour = energy through, 2026-12-02) maps here to how
  the heat is split between the two species. That is a mapping, not a derivation.

Gain over existing methods: none yet. This map is reading only. It isolates the one quantity (downstream e-p coupling
rate) that WC1 shows would decide between two published pictures. No code, data or card.
