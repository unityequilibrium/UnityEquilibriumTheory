# Note: if matter alone drives ψ, MICROSCOPE leaves it invisible to the clocks, to Oklo and to BBN

> Core · Claude, 2026-12-12 (autonomous mode) · sandbox, no claim
> Script: `core/03_lanes/observation/uet_matter_driven_psi.py`. The question, the drivers and the cosmology values are AI choices. The cosmology values are [recall].

## Question
After the T052 FAIL, ψ has no fixed history. ψ in the role of dark energy, with g_c at the MICROSCOPE bound, was refuted. One history is still left, and it needs no new assumption: in route B every mass carries s(ψ), so matter pushes on ψ by itself. How far can that push move ψ?

## Physics in words, before the numbers
- **What acts:**
  - Matter density acts as a force on ψ, because the energy of matter depends on ψ through its masses. The force is proportional to the matter density times the coupling β.
  - The expansion of the universe acts as friction.
- **Where the energy goes:** a little of the matter's rest energy goes into the kinetic energy of ψ.
- **Expected size (guess before calculating):**
  - The motion should come out as β times a number of order 1, so the change in a mass is about β² times order 1.
  - MICROSCOPE allows a strength α = 2β² of about 10⁻¹¹ (T051). So the expected change is about 10⁻¹¹, far below every bound.
- **Extreme cases:**
  - During radiation domination there is almost no matter density, so ψ barely moves.
  - When dark energy dominates, the friction remains but the force weakens.
- **Real situation for comparison:** the field's dilaton runaway class (Damour–Polyakov) uses this same matter push. **Not UET-distinct.**

## Numbers
The calculation is the Klein–Gordon equation in N = ln a, with no potential for ψ:
- β_N = √(α/2) = 2.6×10⁻⁶, from T051 at λ ≥ 10⁸ m.
- β_s = β_N/0.30 = 8.8×10⁻⁶, because the nucleon mass moves 0.30 times as fast as s (NP3).

| What drives ψ (AI choice) | Δln s from BBN to today | Δln s over the last 1.8 Gyr | d ln s/dt today (per yr) |
|---|---|---|---|
| baryons only | −5.4×10⁻¹¹ | −4.7×10⁻¹³ | −2.2×10⁻²² |
| dark matter with full s charge, plus baryons | −1.0×10⁻⁹ | −8.9×10⁻¹² | −4.3×10⁻²¹ |
| **Measured bound** | ≈10⁻² (BBN, 0.6 note) | 5.1×10⁻⁹ (Oklo, 0.16 note) | 1.2×10⁻¹⁶ (T053, 2σ) |
| **How far below the bound** | ≥10⁷ times | ≥570 times | ≥2.9×10⁴ times |

## What this says (AI reading)
- **Matter-driven ψ is invisible.** If only matter drives ψ, route B and MICROSCOPE (T051, L2) together make every variation-of-constants measurement null, at least 500 times below today's sensitivity.
- **Any measured drift means ψ has its own push.** If the clocks, Oklo or BBN ever see a drift, it must come from ψ's own potential (for example the dark-energy role), not from matter. T052 has already refuted the dark-energy role with g_c at the MICROSCOPE bound. That role would need a smaller g_c or a different history.
- **This joins the pieces into one statement:**
  - MICROSCOPE (T051) bounds the coupling.
  - The clocks (T053), Oklo and BBN bound the motion.
  - Under matter-only driving, the coupling bound is about 500 times stronger than the tightest motion bound.
  - Today, the coupling is the measurement that limits ψ.
- **What is not fixed:**
  - Whether dark matter carries the s charge. This changes the result by about 20 times, but every case stays far below the bounds.
  - Whether ψ has a potential.
  - The starting velocity of ψ (taken as 0 at BBN).
- **No claim and no card:** comparing a bound with a bound has no PASS or FAIL. Three physics tests (the matter-era attractor phi' = -2 beta through the general code path, linearity in beta, and radiation-era stillness) and a FORMAL contract (matter_driven_psi_formal) are written. The note stays L0.

## How this joins the rest
- **Line:** route B → T051 MICROSCOPE → T052 FAIL (dark-energy role) → T053 clocks → Oklo → BBN.
- **Answer to the question left open after T052:** "what is ψ's history?" now has a default. If ψ has no own potential, its history is a matter-driven motion too small to see. That is a consistent, testable statement: a detected drift of the constants at today's sensitivity would refute it.
