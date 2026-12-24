# Field map: measured swings of a store on a refilled resource (SW1, 2026-12-17)

Owner chose "Map swing data". Goal: find measured swing data where SW1 (C_SW1_STORE_RESOURCE_SWING, L1)
needs fewer fitted constants than the field's model. Written by Claude Opus 5.5. No data opened, no calculation.

## 1. A structural finding first (in words, from SW1 step 4)

SW1 is free of the consumer's constants only when two things hold together:
growth depends on the resource level (G' != 0) and the intake does not (u' = 0).

- **Eat-to-grow consumers cannot meet this.** In biology growth is yield times intake minus loss,
  G = e u(R) - m. Then u' = 0 forces G' = 0, the off-diagonal term F G' vanishes, the eigenvalues are real
  and there is no swing at all. Any biological swing therefore carries u' > 0, and SW1 reduces exactly to the
  field's consumer-resource / chemostat Jacobian (B1: the field already has it; "UET reproduces it").
- **Gradient-driven consumers can.** For an instability the growth rate is set by the gradient (resource
  level), while the drain on the gradient is the consumer's own flux. BAM is this case (T054, L2).
- So the transfer test belongs to physical instabilities, not to population biology. This was not expected
  before the map; the AI's earlier hope (chemostat, rotifer-algae data) was misplaced.

## 2. Data found

| System | Stores (resource / consumer) | Measured | Field model and its fitted constants | SW1 gain? |
|---|---|---|---|---|
| Earth BAM | baroclinicity / eddy heat flux | 20-30 d period; alpha mu = 0.05/d^2 (Thompson and Barnes 2014) | TB oscillator, 2 fitted | done: T054 PASS, L2 |
| Chemostat, single species | substrate / cells | damped oscillations after a flow-rate shift (Shoemaker et al. 2003, J. Theor. Biol.; Mueller and Bergter 1977) | Monod, mu_max and Ks measured | none: eat-to-grow, B1 |
| Rotifer-algae chemostat | nitrogen / algae / rotifers (three stores) | cycles across a Hopf bifurcation vs dilution (Fussmann et al. 2000 [AI memory]; Yoshida et al. 2003, 2007; Scheuerl and Stelzer 2019) | Monod chain, several constants | none: eat-to-grow and three stores |
| Yeast continuous culture | substrate / cells | oscillation period 1.4-14 h as dilution falls 0.15-0.05 /h (Beuse et al. 1998, abstract) | metabolic oscillation, not consumer-resource | not this mechanism |
| Tokamak L-H dithering (limit-cycle oscillations) | pressure gradient / turbulence / zonal flow (three stores) | ST40: 400-800 Hz, inverse with density (Andrew et al. 2023, Phil. Trans. A); DIII-D (Schmitz et al. 2012); HL-2A (Cheng et al. 2013) | Kim and Diamond 2003 predator-prey model | possible: turbulence is gradient-driven; but a third store (zonal flow) sets the period in the field's model |

## 3. What this means

- No dataset found where SW1 as it stands (two stores) beats the field: biology is the field's own formula,
  and the plasma case has a third store.
- The open, physically meaningful extension is **three stores** (gradient -> turbulence -> zonal flow, as in
  Kim and Diamond): does the gradient-driven structure still remove constants from the swing frequency?
  That is a core question for a wave, not a card. Mapping a tokamak to it would be AI_GUESS.
- Candidates not yet searched: ocean mesoscale eddies on the Southern Ocean baroclinicity (eddy saturation),
  laboratory rotating-annulus "amplitude vacillation". Both are gradient-driven, two stores, and published.

## 4. Data shape

- ST40: one frequency range from an abstract (text), with a density trend.
- Others: text ranges or figures; no table seen. Digits for a card would come from figures, so check
  shape before any brief (memory rule on data shape).
