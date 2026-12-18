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
