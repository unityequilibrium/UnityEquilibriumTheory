# Topic 0.2 update log

## 2026-12-09 - C_STAR_SHARE_BELOW_LIFTED_SHARE raised to L2

- Author: "ยกเป็น L2" (chat). Approval recorded on R_T047_STAR_SHARE_CEILING with the limits: Perseus close (1.4 sigma, AGN-table SFR), A133 above CV1's bound, expected outcome, not UET-distinct.

## 2026-12-09 - T047 run: PASS

- Author: "อนุมัติ T047"; one run. Result R_T047_STAR_SHARE_CEILING; claim stays L0 until the author decides on L2.
- 0 of 13 clusters above SFR < Mdot_out - f Mdot_cool by 2 sigma. Perseus +0.51 dex (1.4 sigma, AGN-table SFR), A1835 -0.15; others 0.56-2.32 dex below.
- Reported: A133's lifted share 0.80 tops CV1's 0.625 (cooling rates differ between papers).
- Expected (source says outflows match or exceed BCG star formation). Not UET-distinct.

## 2026-12-09 - T047 drafted: per cluster, stars below the lifted gas?

- Author: "ร่างการ์ดเลย". Card `docs/standard/tests/T047.json` (DRAFT, CONSTRAINT), claim C_STAR_SHARE_BELOW_LIFTED_SHARE (L0), script `core/03_lanes/persistence/t047_star_share_ceiling.py`.
- Test: SFR_i < Mdot_out,i - f Mdot_cool,i in 13 clusters; PASS if none exceeds by 2 sigma, FAIL if two or more.
- Source outflow rate = lifted mass over travel time at buoyancy speed (capped at sound speed). All 13 rows parse; values not read.
- PASS expected (the source says outflows match or exceed BCG star formation). Not UET-distinct. Awaits author approval.

## 2026-12-08 - SF1: the loop with stars

- Brief PROPOSAL_SF1 found no card on s (an SL1 input from the field); author: "อธิบาย SF1 ก่อน", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_star_split.py`, `sf1_star_split_scan.py`; claim C_STARS_LOWER_THE_FLOOR (L1).
- Condensing share becomes s + f; at s = 1 % the floor falls by a median 0.73 (15 -> 10), at 3 % by 0.55; stability carries over.
- Ceiling s < 5/8 eta - f (6 % at eta = 0.1). At a floor of 10 the allowed s spans 0.4-42 % (median 3.9 %; base case 1.7 %).
- The loop bounds s but does not fix it. Not UET-distinct.

## 2026-12-07 - SL1: does the hole make the whole system last longer?

- Author defined survival as the whole system with per-member ledgers, then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_system_ledger.py`, `sl1_system_ledger_scan.py`; claim C_HOLE_BUYS_TIME_NOT_ENERGY (L1).
- The hole pays e_th (1 - s)/s of the gas rest energy from its spin; gas and stellar fuel last 1.8-25 times longer.
- Whole lifetime U/P: 5-14 times longer early, 0.25-1.9 times at 10 Gyr; after the gas is used the system holds 0.39-0.94 of the energy.
- The hole buys time, not energy. Star formation stays at 1-10 % (negative check). Not UET-distinct.

## 2026-12-07 - CV1: the hole scrapes space - cavities in the loop

- Author chose "ขูด space" = carving cavities, then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_cavity_loop.py`, `cv1_cavity_loop_scan.py`; claim C_CAVITIES_CLOSE_THE_LOOP (L1).
- The cavity is a store (jet power in, enthalpy out over the rise); it sets the delay (0.13-0.56 t_cool at 10) and the lifted share (5/8 eta).
- Lifts of 1.2-3 with width >= 0.3 then pin a steady floor at 12-91 (sphere drag); the pinned tail needs cavities rising >= 2.2 times.
- Axial or no drag: cavities cannot lift gas high enough (agrees with FD1). Survival of neighbours not addressed. Not UET-distinct.

## 2026-12-07 - LD1: the switch steepness from the spread of lift

- Author: "หาความชันจากระยะยก", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_lift_spread.py`, `ld1_lift_spread_scan.py`; claim C_LIFT_SPREAD_SETS_SWITCH (L1).
- Steepness = hazard of the lift spread / (d ln R_crit / d ln u); the pinned t_cool/t_ff is set by the spread's tail, not its median.
- Floor at 10, sphere drag 50 pc: log-normal width >= 0.14, 0.38, 1.3 in ln u for delays 0.1, 0.3, 1 t_cool, median lift <= 1.5, 0.79, 0.06.
- Lifts of 1.2-3 pin 9-100; steady at delay 0.3 only with width >= 0.7 (x_s >= 30). A delay of ~1 t_cool means cycles. Not UET-distinct.

## 2026-12-07 - HL1: the loop as one store law

- Author: "เขียนวงจรเป็นสมการคลัง", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_hole_loop.py` (uses `uet_one_store.flow`), `hl1_hole_loop_scan.py`; claim C_HOLE_LOOP_PINNING (L1).
- Steady state is T045 (P = L); the steady share is CF1's f; the spin drain is JL1.
- New: the loop pins t_cool/t_ff at x* ((1-f)/f)^(1/n) and holds only if n (1-f) > 1.
- Closer to the threshold needs shorter delay: closest steady factor 2.3 at a 0.3 t_cool delay. Floor 10 steady => threshold ~4; threshold 10 => cycles. Not UET-distinct.

## 2026-12-07 - FD1: drag on a filament falling along its axis

- Author: "แรงต้านของเส้นใย", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_filament_drag.py`, `fd1_filament_drag_scan.py`; claim C_SLOW_FILAMENTS_NEED_STRONG_COUPLING (L1).
- End-cap plus side friction is 8-110 times below sphere drag; the lift for 10 rises to 5.8-8.4 and infall to 1100-2100 km/s.
- Full Spitzer viscosity glues the filament: lift ~1 is enough, peak speed ~200 km/s.
- Observed ~100 km/s speeds (recalled) need strong coupling, which also makes small lifts enough. Not UET-distinct.

## 2026-12-07 - UP1: how far must gas be lifted to condense at 10?

- Author: "เทียบเส้นใยแนวรัศมี", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_uplift.py`, `up1_uplift_scan.py`; claim C_UPLIFT_GIVES_THRESHOLD (L1).
- Radial filaments have full buoyancy, so flat sheets (SH1-FC1) do not explain them; lifted gas starts with delta0 = u^0.66 - 1.
- Threshold 10 needs a lift of 8.6 without drag, 1.4-2.2 for a 10-50 pc filament falling back against drag.
- The drag law decides. Comparison with observed uplift radii needs a Test Card. Not UET-distinct.

## 2026-12-07 - FC1: do the flat sheets survive conduction?

- Author: "แผ่นรอดการนำความร้อนไหม", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_sheet_conduction.py`, `fc1_sheet_conduction_scan.py`; claim C_SHEETS_NEED_SUPPRESSED_CONDUCTION (L1).
- At t_cool/t_ff = 10 the Spitzer Field length is 1.6-3.6 r0 (kT 1-8 keV), independent of r0.
- Isotropic conduction wipes out the SH1 sheets unless suppressed below ~1e-2 (l = 1) to ~1e-4 (l = 10) of Spitzer.
- With the field along the sheet, l = 1 survives unsuppressed; narrower sheets still need suppression. Not UET-distinct.

## 2026-12-07 - SH1: shells and sheets instead of blobs

- Author: "แบบจำลองเปลือก", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_shell_modes.py`, `sh1_shell_modes_scan.py`; claim C_THRESHOLD_FROM_FLAT_SHEETS (L1).
- In the fluid equations no l gets geometric compression; every l grows at >= 1/(2 t_TI) (as Choudhury & Sharma 2016 find).
- Without conduction thin sheets grow fastest; a sheet's threshold is 0.41/sqrt(f), f = k_h^2/k^2.
- 10 needs sheets 24 times wider than thick (half-thickness 0.09 r0 at l = 1). Size alone does not help; flatness does. Not UET-distinct.

## 2026-12-07 - SC2: how big must a seed be for the 10?

- Author: "อะไรทำให้ก้อนไม่แตก", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_seed_size.py`, `sc2_seed_size_scan.py`; claim C_THRESHOLD_NEEDS_LARGE_SEEDS (L1).
- Beta fixed at 1 (mixing after about one own mass); bigger seeds meet less gas per own mass and stay compressed longer.
- Threshold 10 needs a seed 0.54-0.69 of the release radius (beta 0.3: 0.145; beta 3: never); small seeds give 1-2.
- That is outside the small-blob model: points to large-scale perturbations (inference). Condensed cloud ~0.005-0.014 r0. Not UET-distinct.

## 2026-12-07 - SC1: does spherical compression give the 10?

- Author: "Spherical compression", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_spherical_compression.py`, `sc1_spherical_compression_scan.py`; claim C_COMPRESSION_THRESHOLD_FROM_CUTOFF (L1).
- Compression alone is unstable at any t_cool/t_ff; the threshold is set by the cutoff beta.
- Fitted beta 0.0244 gives 10.9 (reproduces the field); beta ~ 1 (the source's own reason) gives ~1; 10 needs compression through 16-86 blob masses.
- So the 10 is put in, not derived, in the one-blob model. Not UET-distinct.

## 2026-12-07 - T046 run: INCONCLUSIVE

- Author approved T046; one run. Both nuclei are upper limits (Russell et al. 2013).
- MS 0735.6+7421: 3 x limit x 50 x 10 is 0.30 dex above the MAD floor (at Ho's 15.8 without variability it would be 1.2 dex below; not deciding).
- Zw 3146: limit about as bright as the floor; data cannot tell. Cause: data depth and the allowances chosen before the run.
- Claim C_SPIN_PAIR_NUCLEI_FAINT stays L0. No rescue.

## 2026-12-07 - T046 drafted: nuclei of the spin-store pair

- Author accepted the DE1 brief and the download. Data: Russell et al. 2013 Table 1 (RUSSELL2013_TABLE_1); card T046 DRAFT; claim C_SPIN_PAIR_NUCLEI_FAINT (L0).
- PASS if 3 x the nuclear limit x 50 x 10 stays below the MAD floor in both systems; FAIL only for a bright detection.
- Seen while masking: both are upper limits, so the card can only PASS or be INCONCLUSIVE. Not run; needs author approval.

## 2026-12-07 - DE1: what would decide who pays?

- Author: "What would decide it", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_nucleus_light.py`, `de1_nucleus_light_rafferty.py`; claim C_NUCLEUS_LIGHT_FORECAST (L1).
- Nuclear light from Xie & Yuan 2012 efficiencies: MAD vs spin store ~4 dex apart (18 of 20); disc vs MAD only 0.58 dex.
- MS 0735.6+7421: MAD 1e44+, spin store <= 2e37 erg/s; Zw 3146: 3e43+ vs <= 4e39. Measured nuclei can decide these two.
- Bolometric, X-ray correction not modelled; mapping AI; forecast only; not UET-distinct.

## 2026-12-07 - PB1: who pays for each jet?

- Author: "Per-system budget", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_jet_budget.py`, `pb1_jet_budget_rafferty.py`; claim C_JET_BUDGET_PER_SYSTEM (L1).
- 20 systems: hot gas 3, cold gas through a disc 9, MAD jet 6, spin store 2 (MS 0735.6+7421 0.5 Gyr, Zw 3146 2.3 Gyr).
- Robust: the hot three and the hardest two; 4-9 systems move between disc, MAD and spin store with c_s and the alpha ceiling.
- Rules are AI choices stated before the table; bookkeeping only; not UET-distinct.

## 2026-12-07 - LS1: can a disc carry the last 50 pc?

- Author: "Last 50 pc step", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_last_step.py`, `ls1_last_step_rafferty.py`; claim C_DISC_FEEDING_CEILING (L1).
- Toomre ceiling Mdot_max = 2q sqrt(2(2-q)) alpha c_s^3/(G Q_c), 3 alpha c_s^3/G for Kepler: 0.007 M_sun/yr at 10 km/s, alpha 0.01.
- CF1 rates at 10 km/s, eta 0.1: median alpha 0.04; MS 0735.6+7421 and Zw 3146 need alpha > 1; none do with a MAD jet.
- Sound speed range and Q_c are AI choices; no star formation losses; not UET-distinct.

## 2026-12-07 - CD1: how do cold clouds lose their spin on the way to the hole?

- Author: "Cloud delivery", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_cloud_delivery.py`; claim C_CLOUD_DELIVERY_LAST_STEP (L1).
- Closed form for the ballistic share; drag holds condensed PT1 blobs to the hot gas outside 0.4-6 kpc (chi = 3e3).
- From 1 kpc: 4% reach the 48 pc sphere of influence, 2e-6 reach 0.01 pc; thousands of clouds must merge their spin.
- AI round values, no data; merging is a random-walk toy; matches the field's chaotic cold accretion; not UET-distinct.

## 2026-12-07 - CF1: how much of the cooling gas must the hole take?

- Author: "Cold-feeding rate", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_cold_feeding.py`, `cf1_cold_feeding_rafferty.py`; claim C_HOLE_COLD_FEEDING_FRACTION (L1).
- f = (5kT/(2 mu m_p c^2 eta))(P/L_cool), independent of system size; 1.3e-4 at 3 keV, eta 0.1, P = L_cool.
- 20 Rafferty systems: median 1.3e-3 of the classical rate, at most 0.08; MS 0735.6+7421 highest (0.061 of the Table 2 rate).
- Cold gas can pay every jet hot gas cannot; delivery (angular momentum) not modelled; not UET-distinct.

## 2026-12-07 - PT1: why does the gas regulate near t_cool/t_ff ~ 10?

- Author: "Why t_cool/t_ff ~ 10", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_precipitation_threshold.py`; claim C_BLOB_CONDENSATION_THRESHOLD (L1).
- Field's plane-parallel blob model (Singh & Sharma 2015) reproduced: linear growth is overstable, no threshold; without drag a blob condenses only below 0.7-2.3.
- New closed form with drag: R_crit = (3(2-alpha-h)/(5 alpha_K)) sqrt(5 C |sigma0| r / 16 a); reaching 10 needs blobs of 3-40 pc at 10 kpc.
- Spherical compression, magnetic tension, turbulence, conduction not modelled; criteria are AI choices; not UET-distinct.

## 2026-12-07 - JF1: can hot (Bondi) gas pay for the jets?

- Author: "Hot vs cold feeding", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_hole_feeding.py`, `jf1_feeding_rafferty.py`; claim C_HOLE_HOT_FEEDING_SHORTFALL (L1).
- Bondi rate from first principles matches Rafferty 2006 eqs. 6-7 (10%) and their Bondi ratios (-0.03 dex median, 25 systems).
- 28 systems: hot gas pays 5, spin draw 2, eta > 1.4 in 21 (median eta 36); the spin store could carry 19 of the 21 for 2-106 Gyr.
- Central density is measured far outside R_B; many masses from sigma or K-band; reproduction, not UET-distinct.

## 2026-12-07 - C_BUBBLE_ONLY_BALANCE at L2 (author approval)

- Author: "Approve L2". Approval block on `R_T045_BUBBLE_ONLY_BALANCE`; claim moved from L0 to L2_CONFRONTED.
- Scope unchanged: CONSTRAINT on 20 Rafferty 2006 systems, not discriminating from the field's P_cav = L_cool; p(r_cool) inferred.

## 2026-12-07 - T045 run: PASS (bubble-only balance on Rafferty 2006)

- Author approved T045 and it ran once. Result `R_T045_BUBBLE_ONLY_BALANCE`; claim C_BUBBLE_ONLY_BALANCE stays L0 until the author decides on L2.
- 20 systems: median log10(P_cav/L_cool) + log10 f = +0.22 to +0.79 dex over four variants (PASS limit -0.30).
- Bubbles release a median 27-52% inside r_cool, but P_cav is a median ~12x L_cool, so the power suffices; the field's P_cav = L_cool also holds.
- Not discriminating; weakest variant has 3 systems with nothing released inside r_cool; p(r_cool) inferred, not measured.

## 2026-12-07 - Test Card T045 drafted: bubble-only balance on Rafferty 2006 (not run)

- Author accepted the brief and the downloads. Data: Rafferty et al. 2006 Tables 2, A1, A2 (`RAFFERTY2006_CAVITY_TABLES`), counts only.
- Card `docs/standard/tests/T045.json` (DRAFT, CONSTRAINT); claim C_BUBBLE_ONLY_BALANCE at L0; script refuses to run before approval.
- x = log10(P_cav/L_cool) + log10 f over 20 systems; PASS median >= -0.30, FAIL 95% upper < -0.48, in all 4 variants.
- ACCEPT refused automated access; p(r_cool) comes from t_cool = 7.7 Gyr with T and Lambda each varied by 2.

## 2026-12-07 - Question brief: can bubbles alone balance cooling in real clusters?

- Author: "Test on real clusters". File: `Doc/PROPOSAL_EH1_CAVITY_BALANCE_2026-12-07.md`. No data opened, no card.
- Bubble-only balance needs P_cav/L_cool = 1/f (f = 1 - (p(r_cool)/p(R))^(1/4)), rough 3-6; the field assumes 1.
- P_cav systematics (age, shocks) are a factor 2-3, the size of the effect: CONSTRAINT card at most, INCONCLUSIVE likely.
- Next: author accepts or not; downloads (Rafferty 2006 tables, ACCEPT profiles) need permission.

## 2026-12-07 - EH1: where a rising jet bubble releases its energy

- Author: "Heating channel", then "คำนวณเลย". Code: `core/03_lanes/persistence/uet_bubble_heating.py`; claim C_BUBBLE_HEATING_PROFILE (L1).
- Adiabatic relativistic bubbles keep enthalpy ~ p^(1/4); beta = 2/3: 16% released inside r_c, 44% inside 3 r_c, 68% inside 10 r_c.
- Under global balance the local heat/cool ratio is 2.6 (0.2 r_c), 0.81 (1.41 r_c), 1.6 (10 r_c); shape set by beta.
- Isothermal gas, one channel only (no mixing, sound, shocks, conduction); reproduces effervescent heating; no data.

## 2026-12-07 - JL1: how long the spin store alone can pay a jet

- Author: "คำนวณเลย" on the field map's question. Code: `core/03_lanes/persistence/uet_hole_jet_lifetime.py`; claim C_HOLE_JET_SPIN_LIFETIME (L1).
- From spin 0.998 at k = 1/2 the jet gets 0.091 M c^2; half arrives in ~E/P0, 90% takes 3.8x longer (power ~ Omega_H^2).
- 1e9 M_sun (AI round): at 1e45 erg/s power halves in 2.2 Gyr, half the energy in 5.1 Gyr; at 3e46 erg/s half in 0.17 Gyr.
- Fixed flux without inflow is an AI assumption; reproduces BZ + first law, not UET-distinct; no data.

## 2026-12-07 - Field map: black hole jets and cluster heating (reading only)

- Author: "Black hole jets". File: `Doc/LITERATURE_MAP_BH_JETS_2026-12-07.md`. No code, no data, no card; abstracts read.
- Field: jets from the hole's spin (BZ, MAD, 30-140% efficiency) carve cavities whose 4pV/t balances cooling on average (Rafferty 2006, Olivares 2023).
- Open: the heating channel (XRISM disfavours turbulence), hot vs cold feeding, why t_cool/t_ff ~ 10, how long spin can pay.
- Next (AI choice): can BH2's spin store alone pay for cluster heating over cosmic time? Physics first, then the author decides.

## 2026-12-06 - M-sigma line closed (author decision, no new numbers)

- Author: "Close M-sigma line". File: `Doc/MSIGMA_LINE_CLOSED_2026-12-06.md` (chain MS1 -> SS1, 10 claims at L1, none removed).
- Stands: the chain reproduces King's gate, FGQ's kept wind and the leakage fix; ~M_sigma needs >= ~20% of the sky open, which UET does not fix.
- Reopen on an author mapping for the open fraction, a UET derivation of it or of the e-p coupling, or a measurement.

## 2026-12-06 - Wave SS1: burned share at the shell's own speed (L1)

- Author: "Test shell speed", "คำนวณเลย". Code: `core/03_lanes/persistence/uet_hole_shell_speed.py`, 89 physics tests. Claim `C_HOLE_SHELL_SPEED_THRESHOLD`.
- ZR1's burned share with flow time R/v_s, v_s = max(|Rdot|, R/t) (FGQ); sigma mode reproduces TH1/LK1.
- No leak: 0.0028 -> 0.010 M_sigma (still ~100x low). Leak >= 20% open: 0.98-1.22 M_sigma (was 0.8-1.9); slow shell near M_sigma burns more.
- My pre-run estimate (threshold falls) was wrong for the leaky case. Not UET-distinct.

## 2026-12-06 - Check: ZR1's burned zone against FGQ 2012 (numbers, no new code)

- Author: "No, check FGQ gap", "คำนวณเลย". File: `Doc/FGQ_GAP_CHECK_2026-12-06.md`. Existing ZR1/WC1 functions only.
- At FGQ's settings (L = 1e46, v_s = 1000 km/s, v_in = 30,000 km/s) ZR1's code burns 90% inside 0.65-0.73 pc; FGQ eq. 17 gives 0.75 pc.
- At ZR1's settings (L = 4.6e46 for M_sigma, v_s = sigma = 200 km/s) the same code gives 27-30 pc; ratio 43.8 = L ratio x 5^1.4.
- So the gap is set-up (luminosity, shell speed), not physics. The "< 1 pc" holds for fast outflows only. Not UET-distinct.

## 2026-12-05 - Field map: how open is the sky around AGN outflows (reading only)

- Author chose "Map opening-angle data" after LK1. File: `Doc/LITERATURE_MAP_OUTFLOW_OPENING_ANGLES_2026-12-05.md`. No code, data or card.
- Proxies: NLR bicones (17 Seyferts, half-angles 25-62 deg, f = 0.09-0.53; Fischer 2013), UFO covering 0.4-0.7 (Tombesi 2010; launch scale), simulations (escape along polar channels; UFO angle forgotten after the first clouds).
- None measures LK1's escape fraction of the hot bubble in the Eddington phase; bicone -> escape fraction is an AI_GUESS mapping, so no card yet. Numbers now seen (not blind).

## 2026-12-05 - Wave LK1: a leaking bubble and the threshold (L1)

- Author: "Model energy leakage", "คำนวณเลย". Code: `core/03_lanes/persistence/uet_hole_leak.py`, 32 physics tests. Claim `C_HOLE_LEAK_RESTORES_THRESHOLD`.
- TH1 plus Zubovas & Nayakshin's escape time lambda R/c_b (c_b = 0.085c from the shock). With >= 20% of the sky open the threshold is 0.8-1.9 M_sigma (start 1-30 pc); fully open 1.8-2.2.
- Why: a hole near M_sigma burns its wind within ~10 pc, where only L/c pushes (King's gate). With a few % open it depends on the start radius (0.99 vs 0.065).
- Open fraction is gas geometry, not fixed by UET. Reproduces the field's fix; not UET-distinct.

## 2026-12-05 - Wave TH1: the hole-mass threshold with the chain's own burned share (L1)

- Author: "Derive own threshold", "คำนวณเลย". Code: `core/03_lanes/persistence/uet_hole_threshold.py`, 51 physics tests. Claim `C_HOLE_THRESHOLD_PARTLY_BURNED`.
- Smooth isothermal bulge, burned part pushes as L/c, kept heat as pressure, b(R) from ZR1 at each hole's own luminosity. Burned everywhere gives King (1.0065 M_sigma).
- With ZR1's b(R): M/M_sigma = 0.0023-0.0046 (q = 0-0.5), up to 0.04 with other criteria: 60-400x too light. Lighter holes have thinner winds that cool even less. Half of M_sigma needs 99.8% of the heat lost or leaked.
- Reproduces the field's problem (King 2010 eq. 30, FGQ 2012); the field's fix (leaky or clumpy gas) is not in the chain. AI choices: interpolation, criterion, resting shell. Not UET-distinct.

## 2026-12-05 - Field note: the M-sigma threshold when the wind is not cooled (reading only)

- Author chose "Derive own threshold". File: `Doc/LITERATURE_MAP_UNCOOLED_THRESHOLD_2026-12-05.md`. No code or data.
- The field met this already: FGQ 2012 makes the two-temperature wind energy-driven; King 2010 eq. 30 then gives ~3e6 sigma_200^5, far below the data; Zubovas & Nayakshin 2014 and Tartenas et al. 2025 restore ~M_sigma through energy leaking from non-spherical or clumpy gas.
- ZR1's burned zone (~25 pc) is larger than FGQ's (< 1 pc); cause not yet checked. Next derivation: threshold from b(r), and the leakage needed to return to M_sigma.

## 2026-12-05 - Question brief: M-sigma to data (no card)

- Author chose "M-sigma Test Card". File: `Doc/PROPOSAL_MSIGMA_CARD_2026-12-05.md`. No data opened, no card drafted.
- B1: King & Nealon 2020 already set the same formula against KH13; MS1 reproduces it (4 %). B3: UET minus King = 0, so no difference card (§16.2); a consistency check would have an outcome known in outline (AI recall of KH13).
- Route to a card: derive the threshold with ZR1's burned share (burned inside ~25 pc, kept beyond ~100 pc) instead of one-temperature cooling, after reading Zubovas & King 2012 and FGQ 2012.

## 2026-12-05 - ZR1 burned share at the PIC electron share (number, no new code)

- Author chose "Compute burned share". File: `Doc/ZR1_BURNED_SHARE_PIC_Q_2026-12-05.md`; ZR1 code unchanged.
- q = 0.09-0.17: burned at r_h 0.76-0.79 (was 0.72-0.91), at 1 kpc 0.11-0.19 (was 0.02-0.51); 90%-burned radius 23-24.5 pc, 50% radius 64-76 pc.
- Mostly burned inside ~25 pc, mostly kept as proton heat beyond ~100 pc, unless a faster-than-Coulomb downstream channel exists (unmeasured).
- AI choices are ZR1's (wind set-up, beta ~14). Not UET-distinct.

## 2026-12-05 - Field map: electron heating at fast perpendicular shocks (reading only)

- Topic 0.2, chosen by the author after ZR1. File: `Doc/LITERATURE_MAP_PERPENDICULAR_SHOCK_HEATING_2026-12-05.md`. No code, data or card.
- Perpendicular PIC at 0.26c and Alfven Mach 23-69 gives T_e/T_i 0.11-0.19 just behind the shock (Bohdan 2020); lower-Mach runs give ~0.1 at Mach 10 (Tran & Sironi 2020); solar-wind shocks scatter, ~0.4 near Mach 40.
- Read for the hole's shock (Alfven Mach ~12, sonic ~43): T_e/T_i ~ 0.1-0.2, electron share q ~ 0.09-0.17, between ZR1's Coulomb and equal cases. Not computed.
- Corrects the coupling map: the shock layer is covered by simulations; the downstream proton-to-electron rate is still not.

## 2026-12-05 - Wave ZR1: does Zhang's whistler resonance work at the hole's reverse shock? (L1)

- Question (author 2026-12-05): can the faster-than-Coulomb mechanism of Zhang et al. 2025 couple the shocked wind? Code: `core/03_lanes/persistence/uet_hole_wind_resonance.py`, 35 physics tests. Claim `C_HOLE_WIND_RESONANCE`.
- Derived: the reverse shock is perpendicular (B_r/B_phi = 4.5e-4 at r_h), while Zhang's drive needs quasi-parallel counter-streaming ions; patches need fluctuations ~B_phi (4.6% area at 0.5, 32% at 1). Reflected-ion drift ~25 v_A is at the edge of the whistler window (21 v_A).
- Even at full strength it only gives electrons ~half at the shock: burned share at r_h 0.71 -> 0.91, at 1 kpc 0.02 -> 0.51; 90%-burned radius 22 -> 35 pc. Corrects the map's "King's picture" reading.
- AI choices: Alfven radius, drift estimate, fluctuation model. Not UET-distinct; no data.

## 2026-12-05 - Field map: measured e-p coupling behind collisionless shocks (reading only)

- Topic 0.2, chosen by the author after WH1. File: `Doc/LITERATURE_MAP_EP_COUPLING_DATA_2026-12-05.md`. No code, data or card.
- Cluster shocks: A2146 rules out instant equilibration at 6 sigma (Russell 2022); A665 and A1240 favour Coulomb; Bullet and A520 favoured fast at ~2 sigma (Bullet weakened by SZ).
- Kinetic: Zhang 2025 finds faster-than-Coulomb exchange in magnetized shocks (Alfven Mach ~6), needing the field; Zhdankin 2021 finds no efficient coupling in radiative turbulence.
- The hole's shocked wind (Alfven Mach ~12, sonic ~40, T_p ~1e10-1e11 K) lies outside every measured or simulated case.

## 2026-12-05 - Wave WH1: where does the magnetic wind's proton heat go? (L1)

- Question (author 2026-12-05): after the field dissipates (WD1), is the proton heat kept, burned, or turned into motion? Code: `core/03_lanes/persistence/uet_hole_wind_heated.py`, 87 physics tests. Claim `C_HOLE_WIND_HEATED`.
- Derived: proton heat peaks at ~1% near launch and is turned into speed (0.10c to 0.153c); at r_h 78% motion, 1% field, 0.1% heat, 21% radiated (mostly Coulomb coupling inside 0.01 pc; 4% without).
- At the bubble: sigma_w = 0.0065, shock heats 88% (beta = 14), so the magnetic wind becomes WC1/WC2's problem at higher speed; burned zone 73 -> 45-55 pc. Corrects WD1's "a fifth burned directly" (direct electron share ~4%).
- AI choices: launch mass flux, radius, temperature, cone angle. Not UET-distinct; no data.

## 2026-12-05 - Wave WD1: does the magnetic wind's field dissipate, and is it burned? (L1)

- Question (author 2026-12-05): does a sigma_w = 1 wind lose its field before r_h, and how much is burned? Code: `core/03_lanes/persistence/uet_hole_wind_dissipation.py`, 81 physics tests. Claim `C_HOLE_WIND_DISSIPATION`.
- Derived: fast kink (Giannios & Spruit 2006) leaves 1-2% of the field by r_h, decaying as 1/(1 + ln(r/r0)/theta)^2; a striped wind needs disc polarity flips within 220 yr.
- Electrons take 0.19 of reconnection heat (Rowan 2017) but outpace the 0.1c wind only inside 0.86 pc (my rough guess that they burn everywhere was wrong): at most ~1/5 burned directly.
- Not derived: kink rate in a wide wind, flow acceleration, disc flips. Not UET-distinct; no data.

## 2026-12-05 - Wave WM1: how magnetized is the hole's wind when it hits the gas? (L1)

- Question (author 2026-12-05): what sigma_w does a magnetically launched wind carry out, and what does it do at the reverse shock? Code: `core/03_lanes/persistence/uet_hole_wind_magnetization.py`, 94 physics tests. Claim `C_HOLE_WIND_MAGNETIZATION`.
- Derived: a coasting radial wind keeps sigma_w; Michel's smooth solution has 1/3 kinetic, sigma_w = 1, and arrives at the fast speed, so no shock heat. Exact MHD shock: heated share 86% (sigma_w = 0.01), 2.3% (0.5), 0 (1); beta = 1.2 at sigma_w = 0.065.
- Reading (AI): weakly magnetized winds are heated and keep it (WC1/WC2); magnetic winds keep energy in the field, burned only if the field dissipates.
- Not derived: collimation, field dissipation, seed field of radiation-driven winds. Not UET-distinct; no data.

## 2026-12-04 - Field map: magnetic field in the hole's shocked wind (reading only)

- Topic 0.2, chosen by the author after WC2. File: `Doc/LITERATURE_MAP_WIND_MAGNETIC_FIELD_2026-12-04.md`. No code, data or card.
- Most observed fields belong to the shocked galaxy gas, not the shocked wind (Nims et al. 2015). No measurement of the field in the shocked wind was found.
- Rough jump-condition estimate (AI): post-shock beta = 3/(32 sigma_w), so beta_i = 1.2 needs a wind magnetization sigma_w ~ 0.08 at the reverse shock.
- Radiation-driven winds and shock amplification (Caprioli & Spitkovsky 2014, abstract) point to beta of tens; the turbulence route probably burns little unless the wind is magnetically launched and stays magnetized.

## 2026-12-04 - Wave WC2: how fast must heat reach the electrons? (L1)

- Question (author 2026-12-04): what coupling rate and plasma beta would let the hole's wind be burned far out? Code: `core/03_lanes/persistence/uet_hole_wind_coupling.py`, 63 physics tests. Claim `C_HOLE_WIND_COUPLING`.
- Derived (sigma = 200 km/s): burned zone 73 pc with Coulomb coupling, at most 365 pc with full coupling; half way needs coupling 19 times Coulomb. R_C grows as A^(2/5) on the electron plateau.
- Turbulence burns more than half its power only below beta_i = 1.2 (Kawazura 2019), i.e. B ~ 0.015-0.075 G in the shocked wind. Correction: WC1's "about r_h" holds only to a factor ~2 (time definition).
- Not derived: the coupling mechanism and the field. Not UET-distinct; no data.

## 2026-12-04 - Field map: electron heating behind fast shocks (reading only)

- Topic 0.2, chosen by the author after WC1. File: `Doc/LITERATURE_MAP_ELECTRON_HEATING_2026-12-04.md`. No code, data or card.
- At the shock: SNR Balmer data give T_e/T_p ~ (400 km/s / V)^2 (Ghavamian 2013), while PIC at 0.075c gives 0.3-0.5 (Vanthieghem 2024). Neither covers a fully ionized 0.1c shock.
- WC1 code check: more heat at the shock makes protons cool more slowly (6.8e8 to 1.1e9 yr), so only downstream coupling decides R_C. No downstream rate was found (King & Pounds 2015: "considerable physical uncertainty").
- Data lean to FGQ (no 1T Compton X-ray bump, Bourne & Nayakshin 2013) but do not decide.

## 2026-12-04 - Wave WC1: where the hole's wind is burned or kept (L1)

- Question (author 2026-12-04): what sets the cooling switch MS1 borrowed? Code: `core/03_lanes/persistence/uet_hole_wind_cooling.py`, 77 physics tests. Claim `C_HOLE_WIND_COOLING`.
- Derived: Compton cooling time ~ R^2/L, flow time R/v_s, so the wind is burned inside R_C = L/(K v_s). At sigma = 200 km/s, v_s = sigma: King (one temperature) 885 pc, about 26 r_h; FGQ (Coulomb-coupled electrons) 33 pc, about r_h = 34 pc.
- Reading (AI): MS1's cooled shell has room in the galaxy only under King's assumption; with FGQ the burned zone ends near the hole's own sphere.
- Not derived: electron heating beyond Coulomb, mixing; v_s is an AI choice. Not UET-distinct; no data.

## 2026-12-04 - Wave MS1: a cooled hole wind stalls bulge gas below M_sigma (L1)

- Question (author 2026-12-04): does the energy flowing through a black hole stop its growth at M ~ sigma^4? Code: `core/03_lanes/persistence/uet_hole_feedback_msigma.py`, 109 physics tests. Claim `C_HOLE_FEEDBACK_MSIGMA`.
- Derived: d(R Rdot)/dt = 2 sigma^2 (M/M_sigma - 1) exactly; M_sigma = 3.1e8 M_sun at 200 km/s; the cooled wind passes about 2% of its power and burns the rest.
- An uncooled wind passes 2/3 as P dV, keeps 1/3 as heat and has no mass threshold, so sigma^4 needs the cooled regime. King's 3e8 and 1230 km/s are reproduced.
- Not derived: the cooling switch, dark matter in sigma. Not UET-distinct; no data compared.

## 2026-12-04 - Field map: where the M-sigma relation comes from (reading only)

- Topic 0.2, chosen by the author. File: `Doc/LITERATURE_MAP_M_SIGMA_2026-12-04.md`. No code, no data, no card.
- Rival explanations: feedback (King 2003, M = f_g kappa sigma^4/(pi G^2)) or the averaging of uncorrelated masses through mergers (Jahnke & Maccio 2011).
- Against averaging: dwarf galaxies stay on sigma^4, while averaging predicts sigma^2 (King & Nealon 2020). JWST holes at z = 4-7 sit above M-M_star but not above M-sigma (Pacucci 2023).
- Link: the author's "shares energy" image matches feedback (an AI mapping). Next: the author chooses whether to derive M_sigma from UET energy flow.

## 2026-11-30 - Wave BH2: a spinning hole as store, burn and trace (L1)

- Topic 0.2. Code: `core/03_lanes/persistence/uet_hole_engine.py`, 65 physics tests, 12 mutations caught. Claim `C_HOLE_ENGINE`.
- Derived: A spinning black hole has a store M - M_irr and its area is the trace that cannot be used again.
- Limits: Topic 0.2, author 2026-11-17. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Wave BH1: an orbiting body and its black hole share energy through the horizon's shear (L1)

- Question (topic 0.2, author 2026-11-17): does what orbits a hole use energy together with it? Code: `core/03_lanes/persistence/uet_orbit_hole_exchange.py`, 57 physics tests.
- Derived: P = (16/45) M^6 F with the F of C_L3_TIDAL_SETTLING; it is the shear term of C_HORIZON_LEDGER; k2 Dt = R/60c.
- Result: a non-spinning hole takes v^8 of the wave power (shortens the orbit); a fast spinning one gives. Too small to be why orbits last.
- Field: Poisson 2004 and Alvi 2001 reproduced; no Test Card. Open: discs, magnetic extraction, interior, information.
