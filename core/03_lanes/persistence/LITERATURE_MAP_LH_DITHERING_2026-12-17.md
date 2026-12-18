# Field map: L-H dithering (limit-cycle oscillations) against SW3 (2026-12-17)

Owner chose "Map L-H data". Claim under question: C_SW3_CYCLE_TERM (L1): a finite transfer capacity from
turbulence to zonal flow is enough for a cycle, and more heating crosses a Hopf point. Written by
Claude Opus 5.5. No data downloaded; one paper's full text read (Andrew et al. 2023).

## 1. What is measured

| Source | Finding |
|---|---|
| Andrew et al. 2023, Phil. Trans. R. Soc. A 381, 20210225 (ST40) | Dithering H-mode appears at power close to the L-H threshold; cycle frequency 400-800 Hz, falling with core density (figure 3a, about a dozen shots, with a fitted line). Their own toy model needs an extra MHD damping term; "if Em = 0 ... dithering would not appear" |
| Xu et al. 2011, PRL 107, 125001 (EAST) | Quasi-periodic Er oscillation below 4 kHz at marginal power; L-I-L at marginal power, L-I-H at higher power (as quoted by Andrew et al.) |
| Conway et al. 2011, PRL 106, 065001 (ASDEX Upgrade) | Below the threshold at low density a limit cycle between turbulence and GAM shearing; at higher density the cycle is diminished |
| Schmitz et al. 2012, PRL 108, 155002 (DIII-D) | Direct evidence of zonal-flow predator-prey oscillations triggering the transition |
| Cheng et al. 2013, PRL 110, 265002 (HL-2A) | Two types of limit cycle with opposite ordering of Er and turbulence |
| Zohm 1994, PRL 72, 222 | Dithering as a limit cycle with an intrinsic L-H time scale |
| Kim and Diamond 2003; Kim and Thiruthummal 2024 | Field model: turbulence, zonal flow and mean shear (pressure gradient squared); dithering near Q_c, then H-mode |

## 2. SW3 against the observed pattern (in words)

- **Agrees:** cycles start as heating rises past a threshold (SW3: Hopf crossed by raising P0), and the
  turbulence and the flow are out of phase (predator-prey).
- **Disagrees:** in experiments the cycles occupy a **window** near the threshold and end in a steady H-mode
  at higher power. SW3 has no exit: above its Hopf point the cycle persists however strong the heating
  (paradox of enrichment). The exit to H-mode in the field's model comes from mean-shear suppression of the
  turbulence by the steepening gradient; that term is not in SW3.
- **Not constant-free:** the SW3 frequency at Hopf, sqrt(A2), needs a, b, K and the drain constants. No
  experiment measures those separately, so a frequency comparison would be a fit, not a test.
- The density trend on ST40 (frequency falls with density) is not addressed by SW3 without a mapping of
  density into its constants; that mapping would be an AI guess.

## 3. Decision

No Test Card (brief would stop at A3: the UET-to-plasma mapping is AI_GUESS, and B2/B3: the field's
Kim-Diamond model already gives the window, SW3 gives less). Recorded as: SW3 supplies a cycle but not the
observed cycle window; the store law reproduces the onset and misses the exit, which needs the
gradient-dependent suppression term. Whether that suppression term is itself a store-law term (a store
whose growth is cut by the resource it grows on) is the next core question, not a data question.

## 4. Data shape

ST40 figure 3a: frequency versus density, about 12 points, figure only (digits would come from the plot).
Other sources: single values or ranges in text.
