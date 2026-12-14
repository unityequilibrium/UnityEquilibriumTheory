# Topic 0.22 update log

## 2026-12-13 - Unchecked item settled: Kleidon's 0.034 is GPP over transpiration (line stays paused)

- The dataset is cited as "GEOS-Carb CASA-GFED 3-hrly GPP Re Fluxes" (doi:10.5067/5MQJ64JTBQ40), so A is gross; Kleidon 2021 divides it by GLEAM transpiration E_t, not total E. PF1's "soil evaporation" and "night respiration" gap items do not apply; GLEAM has no night loss.
- Same basis, AI climates, no fit: LA1 x DW1 gives 2.66 (2.51-2.76) gC/kg humid, 1.57 (1.37-1.70) dry; Kleidon's histograms (text) peak near 2.3 and 1.85, median 2.0. These data fed his fit and are now SEEN_FULL: consistency only, not a test.
- No new work; plant line stays paused (2026-12-11). PROPOSAL_LEAF_DEFICIT_WUE_FLUXNET_2026-12-11.md A2 "[unchecked] GPP or NPP" is answered: GPP.

## 2026-12-11 - Search: one selection rule for maximum power and least cost (overlaps closed Q1)

- Dewar 2010 already unifies plant optimisation theories via MEP (contested); Wolf et al. 2016 give the stomatal ESS under competition for water; beta is estimated from d13C against soils (Cheaib 2025), not derived.
- The question overlaps Q1 "R* or MaxEP", which the author closed (STRESS_14); cause: Claude did not grep earlier maps first. Not reopened. Open, field-level only: a mechanistic beta.

## 2026-12-11 - Search: plant C:N from optimality already exists

- Dong et al. 2022 (leaf N = optimal Vcmax N + structural N), Smith et al. 2019 (Vcmax from climate, 64%), McMurtrie 2008 and Caldararu 2019 (whole-plant C-N allocation), Raven 2003 (algae vs land C:N from composition).
- The "possibly open" piece is answered by least-cost theory (same family as PF1). Not seen (one search): optimal C:N chained to the grazing/detritus split, whose link (Cebrian) is a fit.

## 2026-12-11 - Field map for share f3 (plant to animal, both paths)

- Author in chat: "Both paths" (f3 counts grazing and detritus). `Doc/LITERATURE_MAP_F3_PLANT_TO_ANIMAL_2026-12-11.md`.
- Field: plant nutrient content sets the grazing/detritus split (Cebrian 1999, empirical); land vs water (Shurin 2006, Elser 2000); production efficiency is life history, not body heat (van der Meer 2021, corrects Claude); metabolic theory for whole systems.
- Possibly open (unsearched): plant C:N from structural cost, which would predict the split without a fit.

## 2026-12-11 - Dry low-g_a search: also answered (plant line reproduces the field)

- Sexton et al. 2021: at low boundary-layer conductance leaf temperature changes canopy WUE through VPD_leaf; Tarin et al. 2020: semi-arid woodland EC g1 matches leaf g1 once post-rain days are removed.
- Same physics as canopy decoupling (Omega); PF1, LA1, DW1 all reproduce the field. No card; levels unchanged. Plant line paused unless the author asks.

## 2026-12-11 - B1 search: field already answered leaf versus air deficit (no card)

- Knauer et al. 2018 (GCB 24:694): six forest EC sites; G1 less sensitive to canopy-surface versus measurement-height meteorology; energy-balance non-closure dominates. `bigleaf` computes VPD_surf.
- LA1 reproduces the field (small effect at high g_a); stays L1, no card. Cause: brief drafted before the B1 search. Possibly open, unsearched: low-g_a dry sites.

## 2026-12-11 - Question brief: leaf versus air deficit on FLUXNET (no card yet)

- `Doc/PROPOSAL_LEAF_DEFICIT_WUE_FLUXNET_2026-12-11.md`: does GPP/LE follow leaf-surface D (LA1) or air D (P-model)? Rival b = 0, chain b in [-1, -0.5].
- Correction: beta = 146 comes from leaf d13C, not FLUXNET; DW1's daytime weighting is already field practice, so LA1 is the only differing step.
- Kleidon's 0.034 is model over model (CASA/GLEAM), possibly NPP; not used as a comparator. Next: one search for B1, then L0 claim and card.

## 2026-12-11 - Wave DW1: daily cycle (L1, core)

- Code `core/03_lanes/persistence/uet_daily_wue.py`, 6 physics tests; claim C_DW1_DAILY_WUE.
- Daily factor 0.73-0.90; slow and instant stomata agree; joined eta_water now brackets Kleidon's 0.034.

## 2026-12-11 - Wave LA1: canopy warmer than air (L1, core)

- Code `core/03_lanes/persistence/uet_leaf_air.py`, 6 physics tests; claim C_LA1_LEAF_AIR.
- WUE factor 0.76-0.98; dry sites lose more. Needs the aerodynamic conductance g_a, a position value.

## 2026-12-11 - Wave PF1: the two paths joined (L1, core)

- Code `core/03_lanes/persistence/uet_plant_share.py`, 8 physics tests; claim C_PF1_PLANT_SHARE.
- Joined leaf-level eta_water 0.04-0.06 vs Kleidon's fitted 0.034; the gap is the leaf-to-ecosystem step, not yet computed.
- No data opened. Kleidon's data (CASA-GFED, GLEAM) and P-model's beta fit (FLUXNET) cannot test this; a card needs data neither used.

## 2026-12-11 - Field map: how much light plants keep (f2 of the supply chain)

- Author in chat: research f2 by both paths together (position and selection), starting where Claude recommends.
- Map `Doc/LITERATURE_MAP_PLANT_LIGHT_SHARE_2026-12-11.md`: Kleidon 2021 (transport limit by maximum power, median 0.77%, r2 0.66, WUE assumed) = path A; P-model least-cost optimality = path B.
- The two meet at WUE: Kleidon assumes it, P-model predicts it. One search found no work joining them (not proof none exists).
- No data opened, no card. Next: physics in words for the joined wave, then the author decides.

## 2026-11-30 - Wave SC1: layer 3 with a store in each structure (L1)

- Topic 0.22. Code: `core/03_lanes/persistence/uet_store_closure.py`, 63 physics tests, 11 mutations caught. Claim `C_L3_STORE_CLOSURE`.
- Derived: If every structure lives on its own store (de/dt = c R - P, gone at zero, dividing at E), the steady threshold is R* = P / c for every store size, store-conserving division and uptake noise, the same as the registered 1/(a tau); a larger store gives no advantage under steady supply and is a cost (P + mu e_bar)/c when structures are lost from outside.
- Limits: Topics 0.22 and 0.25; replaces the birth closure where LT1 found it fails. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Mixture test stopped before a card (INCONCLUSIVE): AI question design

- Masked look at preprint v2 (author permission): figures only, no data repository, no table of death rates; a caption showed two-sided limits, so the shape is no longer blind.
- Prediction A without a ceiling contradicts the abstract already seen (several-fold over four decades); B needs an unmeasured recycled fraction. Brief section E; claim note corrected.
- No evidence against the population law gamma = P/F. Any bounded form must be a new L0 claim on another system (16.4).

## 2026-11-30 - Wave LT1: persistence on shared ash; two-type predictions frozen before the data (L1)

- Question (topic 0.22): what does layer 3 give for survival on the ash of the dead, alone and in a mixture? Code: `core/03_lanes/persistence/uet_shared_ash.py`, 103 physics tests.
- Derived: gamma = P/F for a recycling population (a step without sharing); loser of a mixture dies at gamma (1 + (c1/c2) N1/N2), winner stops dying.
- Scope limit: the published lag (Schink 2019, seen) fits the store closure; the registered layer-3 birth closure would give growth instead.
- Frozen: predictions A (linear), B (saturating), null. Preprint with data: abstract seen only. Claim C_SHARED_ASH at L1. Next: author permission for a masked data-shape check.
