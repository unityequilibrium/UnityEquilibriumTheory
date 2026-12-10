# Question brief: two clock ratios, one ψ drift in route B (T053, 2026-12-10)

Status: brief and draft card. The author chose "α clocks in route B" and then "Draft the α card" (chat, 2026-12-10). The data choice, the two-clock design and the criteria are AI proposals; the author approves or changes them with the card.

## Author-frame warning

The author's lean is g_c = 0. Then nothing moves and both clocks read zero, as in the field. All measurements so far are null, so this card is a consistency check: no outcome separates the author's UET from the field.

## A. Question and mapping

- **A1.** In route B, do the Yb⁺ E3/E2 ratio (sensitive to α only) and the Yb⁺ E3/Cs ratio (mostly μ) give the same present ψ drift d ln s/dt? Claim `C_T053_ROUTE_B_CLOCKS_ONE_DRIFT` (new, L0), built on `C_ALPHA_ROUTE_B` (wave AR1).
- **A2. Field map.** Clock tests of varying constants use the parametrisation of Flambaum and Dzuba 2009 (Eq. 10), with α, μ and X_q = m_q/Λ_QCD as **independent** unknowns (Lange et al. 2021 does this: it takes X_q from Guéna et al. 2012). Unified and dilaton models tie them together, with model-dependent ratios (Calmet-Fritzsch 2002, Langacker-Segrè-Strassler 2002, Damour-Donoghue 2010).
- **A3. Mapping, and who chose it:**
  - route B and "gauge as given" are the author's;
  - holding the gauge couplings at a high scale is an AI reading;
  - the light-quark screening weight w is an AI range (AR1): the card evaluates w = 1, 11/18 and 2/9;
  - the clock sensitivity coefficients are AI_FROM_FIELD (Flambaum-Dzuba, Lange);
  - treating the two clock results as independent is an AI assumption.

## B. Should there be a card?

- **B1.** The field already bounds α and μ drifts from these clocks, each on its own. Route B fixes their ratio, so the two ratios must give one drift. That joint condition is the only new element.
- **B2. Rival.** Standard Model + GR: no drift, both ratios at zero. Unified models: other fixed ratios.
- **B3. Discrimination forecast (disclosed, not blind).** The Lange paper was read in full for T050.
  - Hand estimate at w = 1: E3/E2 gives d ln s/dt = (7.9 ± 8.7)e-17 /yr, and E3/Cs gives (3.9 ± 4.3)e-17 /yr. χ² ≈ 0.17. **Expected PASS.**
  - Combined drift about (4.7 ± 3.9)e-17 /yr, so the 2σ interval is about −3e-17 to +1.2e-16 /yr.
  - The rival passes too. Discrimination is zero while both data are null.
- **B4. Data shape.** Three short text excerpts, one number each for the data: `LANGE2021_CLOCK_ALPHA_DRIFT` (E3/E2 drift), `LANGE2021_CLOCK_MU_DRIFT` (E3/Cs raw drift, already registered) and `FLAMBAUM_DZUBA_2009_SENSITIVITY` (coefficients, downloaded with the author's permission today).
- **B5. Independence.** No clock data were used to set the route-B charges (σ terms, QED and QCD running, NP1-NP3, AR1). The E3/Cs number is the raw ratio drift, not Lange's μ inference (which needed X_q from elsewhere).

## C. What each outcome would mean

- **PASS (expected):** the fixed α:μ:X_q link of route B is consistent with both clocks. It also gives the route-B bound on today's ψ drift, free of the X_q assumption that Lange's μ value needed.
- **FAIL (χ² > 9 at every w):** the two clocks would need different ψ drifts. That would hit route B's fixed charge ratio (the mapping: gauge couplings held at a high scale), not the core equation.
- **INCONCLUSIVE:** χ² between 4 and 9, or the verdict depends on w.
- Not reachable here: a test of the T040/T052 scenario. T052 already refuted it, and it is not reused.
