# Calm melt or no wall contact: where the microgravity crystal gain comes from (2026-12-15)

Question: for a centimetre-scale germanium melt in Bridgman growth, how far does residual acceleration in orbit reduce buoyant flow, is dopant transport then diffusion-controlled, and how does that compare with losing the hydrostatic pressure that presses the melt onto the crucible?

Script: `Code/03_Research/microgravity_melt_convection.py`. Sandbox, no claim. Not UET-distinct: low-Prandtl buoyant-flow scaling and detached Bridgman growth. Material values are [recall]; L = 1 cm, h = 5 cm and the 30 um gap are AI choices. The legacy profile figures (45 cm^-2 defects, 94 % "vacuum dissipation") are LEGACY_UNREVIEWED.

## Results
| Acceleration | Grashof | Solutal Peclet over 1 cm |
|---|---|---|
| 1 g | 7e5 | flow is inertial; far above 1 |
| g-jitter 1e-3 g | 697 | above 1e3 |
| g-jitter 1e-4 g | 70 | about 900 |
| quasi-steady 1e-6 g | 0.70 | 9.1 |

- Diffusion control (Peclet 1) over 1 cm needs 1.1e-7 g. At 1e-6 g it holds only below 4.8 mm.
- Hydrostatic head over 5 cm falls from 2.75 kPa (0.14 of the 20 kPa capillary pressure across a 30 um gap) to 2.75 mPa.

## Reading
- Orbit reduces the flow a millionfold, but a centimetre melt still is not fully diffusion-controlled at 1e-6 g, and g-jitter brings the flow back.
- What changes decisively is the pressure on the wall. That fits the field: the flight results with the largest defect reductions were grown without wall contact (CdZnTe 75,000 to 800 cm^-2 on USML-1/2; detached Ge about ten times fewer dislocations, Croll et al.).
- Because the head at 1 g is already below the capillary pressure, detachment is also possible on the ground with gas-pressure control. The field reports this too [recall]. So the orbital advantage is real but narrower than "space makes perfect crystals".
- The AI guess before the run (Peclet near or above 1 at 1e-6 g; head falls a millionfold) matched.

## Checks
- Peclet is linear in g and cubic in L, exactly.
- Peclet returns 1 at the computed threshold acceleration.

## Limits
- The viscous scaling is invalid at Grashof above 1. The ground and g-jitter rows overstate the speed, but they stay far above Peclet 1 either way.
- The u in um/s equals Peclet numerically only because L/D = 1e6 here.
