# Candidates for the next blind target (2026-12-18)

Owner chose "Look for a new blind target". Written by Claude Opus 5.5. Two paper searches. Nothing downloaded,
no lab results read in detail (one drift period was seen in passing, see 2).

## 1. What the last three lines taught (why they stopped)

| Line | Stop | Lesson |
|---|---|---|
| Mars BAM | radiative damping as fast as the swing | the resource must relax slower than the swing |
| Seasonal BAM | summer storms make part of their own gradient (Hadas 2026) | the resource must be set from outside, not by the consumer |
| L-H hysteresis | the field already has it (Ball, Dewar and Sugama 2002); no paired data | the number must be one the field has not computed, with data that exist |

So a good target has: an external resource fixed by the experimenter, a slow resource relaxation known
from first principles, a measured swing period, and no published forcing-only formula for that period.

## 2. Candidates (AI ranking)

| Rank | System | External resource | Swing | Field's rival | Data | Open issues |
|---|---|---|---|---|---|---|
| 1 | Differentially heated rotating annulus, amplitude vacillation | imposed wall temperature difference dT and rotation Omega, both set by the experimenter | wave-amplitude vacillation, periods of order hundreds to thousands of seconds [seen: a wave-3 drift period of about 2000 s in Read et al. 2017, which is drift, not vacillation] | Pedlosky's two-layer finite-amplitude model (1970s; revisited by De Ro, Demaeyer and Vannitsem 2026, Chaos): vacillation from Ekman dissipation, Lorenz-like | Read et al. 2017 (Chaos 27, 127001; full text indexed) give the "mean natural period of the unperturbed vacillation" with dT0, Omega; Castrejon-Pita and Read 2007 (air annulus); Fruh and Read papers [AI memory] | (a) the store-law mapping: sigma_E from the imposed dT via the Eady rate, tau_b from the Ekman spin-down time H/(2 sqrt(nu Omega)); who chose it: AI_FROM_FIELD only if a source ties amplitude vacillation to growth times damping; (b) Pedlosky may already give the same scaling, then B1 = "UET reproduces Pedlosky" and no difference card; (c) blind is possible only if the parameters are read without reading the period |
| 2 | Northern Hemisphere BAM, annual mean | Held-Suarez forcing is symmetric, so the forcing-only rule gives the same period as the south | BAM periodicity | Thompson and Barnes oscillator (fit) | ERA5 (download) | the north has land and stationary waves; the AI recalls that its BAM periodicity is weaker; a forcing-only "same period" is likely a known failure |
| 3 | Titan or other planets' annular modes | stellar heating | eddy-energy pulses (Battalio and Lora 2021) | none for frequency | simulations only for Titan | no observations: not a confrontation |

## 3. Recommendation (AI)

Candidate 1, the annulus, is the only one where the resource is set from outside by the experimenter and
the damping time follows from textbook constants (viscosity, rotation, depth). Before any brief, the next
step is a field check on Pedlosky's model: does it give a closed vacillation period in terms of growth rate
and Ekman damping? If yes and it equals sqrt(sigma_E / tau_b) in form, the store law only reproduces it
(L1, no card). If it differs or gives none, a blind test on published annulus runs is possible.

Blindness rule for candidate 1: extract dT, Omega, geometry and fluid from the papers' methods sections
only; compute and commit the periods; then open the results sections.

## 4. Pedlosky check (2026-12-18, owner: "Check Pedlosky")

Read: De Ro, Demaeyer and Vannitsem 2026 (Chaos, PMID 42742357), passages on Pedlosky's model.
- Pedlosky's weakly nonlinear two-layer model couples the wave amplitude A(T) to a zonal-flow correction
  through memory modes V_k(T) that relax as exp(-gamma h(k) T), gamma proportional to Ekman dissipation.
  Each V_k is "an exponentially weighted memory variable of the wave amplitude A^2".
- This is the same structure as Moon, Manucharyan and Dijkstra 2021 (eddy memory, period proportional to the
  geometric mean of the memory time and the equilibration time), which RC5 already identified as the field's
  oscillator for the BAM. Inviscid limit: integrable double-well oscillation; with dissipation: Hopf,
  period doublings, Lorenz-like chaos (Pedlosky 1970s; De Ro et al. 2026).
- **Verdict (B1): the field already has a forcing-only vacillation frequency of the form
  sqrt(growth rate x damping rate)** for the annulus geometry. The store-law relation omega0^2 = sigma_E/tau_b
  is the same form. An annulus test would test Pedlosky's (and Moon's) scaling, not anything the store law
  adds. Recorded as "UET reproduces Pedlosky's vacillation scaling" (L1-level reading, no new claim); no
  difference card. Caution: this verdict is an AI inference from the model's structure (memory modes with
  Ekman decay, as in Moon et al.); an explicit vacillation-period formula from Pedlosky was not read.
- What could still differ: the O(1) prefactor. T054's prefactor came from the store law with the Eady
  coefficient, without a fit; Pedlosky's comes from the weakly nonlinear expansion and holds only near onset.
  A test of the prefactor alone would need annulus runs well above onset with tabulated dT, Omega, geometry
  and vacillation period; the AI could not judge from passages whether such a table exists. Weak gain.

## 5. Where this leaves the blind-target search (AI)

All three frequency candidates (seasonal BAM, L-H, annulus) end at a form the field already has. The
store-law frequency rule is a reframing of the eddy-memory oscillator, confirmed for the SH annual mean
(T054, L2). A type-2 blind number would need a quantity the field's oscillator does not fix: for example,
the prefactor in a regime far from onset, or a system where the field has no oscillator model at all.
