# What does UET say about holding heat in the D-He3 plasma? (topic 0.32, 2026-12-14)

Question: the route summary found the hardest step, high beta with tokamak-class heat confinement. Does UET's core
equation or store law say anything about it?

## The author's frame used
From core/AUTHOR_PROPOSITION.md section 2:
- behaviour is energy flowing through;
- capital (the store) is T D, free energy above equilibrium;
- burn is T Sigma;
- steady state is capital in equal to capital burned (C_L3_ONE_STORE);
- lifetime is tau = integral dF / P(F) (C_B7_FREE_ENERGY_BURN).

## Physics in words
- The hot plasma is a store. Charged fusion power is the inflow; heat leak and radiation are the burn. Ignition,
  "inflow equals burn", is the Lawson condition in UET's words.
- The burn function P(F) is where the heat diffusivity chi lives. The parent action has nothing about plasma
  transport, so it cannot fix chi. As with the pipe-flow rates in C_PUFF_STORE_TRANSITION, the rate must come from
  experiment or plasma theory.
- What the store law does give: a steady store survives small kicks only if the burn rises faster with the store
  than the inflow does. In the field this is the thermal stability of a burning plasma.

## Numbers
Script: `Code/03_Research/uet_store_view_dhe3.py`.
- Usable share of the store (C_L3_ENTROPY_DIVIDER) against a 300 K wall: 0.9999642 at 10 keV, 0.9999958 at 100 keV.
  UET's store equals the field's stored energy W to 4 parts per million.
  - Check: the share is 0 when the divider is as warm as the store. It tends to (gap)^2/(2 T0^2) for a small gap
    (4.918e-5 vs 4.901e-5 at 1 %).
- Stability at fixed density for the 66 cm, 10 T, R 0.9 device (n_i 5.0e20, one temperature):

| T (keV) | net inflow (MW/m^3) | inflow exponent h | stable if burn exponent m > h: classical (0.5), Bohm (2), gyro-Bohm (2.5) |
|---|---|---|---|
| 50 | 3.1 | 4.1 | no, no, no |
| 60 | 5.5 | 2.3 | no, no, yes |
| 70 | 7.1 | 1.1 | no, yes, yes |
| 80 | 7.5 | -0.3 | yes, yes, yes |
| 90 | 6.5 | -2.5 | yes, yes, yes |
| 120 | below zero | - | no burning state |

- Net inflow peaks near 80 keV, because cyclotron loss grows as T^2.5. Above the peak the store regulates itself
  whatever chi is: a "regulated burner" in the layer-3 sense (C_L3_BURN_LAW_SELECTION).
- Below the peak, the better the confinement (the classical-like m 0.5 the small device needs), the more unstable
  the plasma: it runs away in temperature.

## What it means
- UET does not answer the hardest step. Its core equation fixes no heat-leak rate. This is a plain negative: the
  confinement gap is outside what UET now derives.
- What the store view adds is a framing, not new physics:
  - ignition is the store balance;
  - a small, well-confined D-He3 plasma should sit on the hot side of its net-inflow peak, about 80-100 keV, where
    the cyclotron loss makes it self-regulating.
  - This agrees with the channeling wave's best T_i of 90-100 keV.
- Not UET-distinct: the field's zero-dimensional burn-stability analysis gives the same condition.
- For the theory loop: the parent action would have to say something about transport across a field (for example
  through the portal coupling to matter) before UET could speak to the hardest step. Nothing in the current
  records does.

## Status
Sandbox, no claim. AI choices: one temperature, fixed density, and the transport scalings [recall].
