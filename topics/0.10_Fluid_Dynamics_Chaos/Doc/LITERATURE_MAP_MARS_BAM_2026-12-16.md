# Field map: baroclinic annular mode on Mars (2026-12-16)

Question (owner's choice "Mars forecast", 2026-12-16): can the store-law relation
natural frequency^2 = sigma_E / tau_b (RC4/RC5, confronted on Earth in T054) give the Mars BAM period
before reading the measured value? Written by Claude Opus 5.5. No calculation yet (physics before mathematics).

## 1. What the field has found

| Source | Finding | Data |
|---|---|---|
| Battalio and Wang 2019, Icarus 321, 367 (doi 10.1016/j.icarus.2018.10.026) | Southern-hemisphere storm area on Mars shows a pseudo-periodicity near 20 sols, "similar to" the eddy kinetic energy, traveling waves and Earth's BAM (abstract) | MGS Mars Daily Global Maps, MACDA reanalysis |
| Battalio and Lora 2021, arXiv 2102.10463 | First identification of an EKE annular mode (BAM analogue) on Mars and Titan; on Mars it explains almost twice the EKE variance it does on Earth; it leads regional dust activity by a few sols | MACDA and EMARS reanalyses, TAM Titan model |
| Battalio and Wang 2020, arXiv 1912.01042 | Mars eddies split into P <= 1 sol (tides), 1-8 sol (baroclinic), 8-60 sol bands; the 8-60 sol band spikes in large dust storms | MACDA |
| Leovy 1969, Appl. Opt. 8, 1279 | Mars responds radiatively in about a day, about 50 times as fast as Earth | theory |
| Greybush et al. 2019 (EMARS v1.0) | Hourly gridded reanalysis MY 24-33, public | reanalysis |

## 2. What this means for a test

- **Not blind.** A period near 20 sols is already in a published abstract, now read. Any card would be
  CONSTRAINT, disclosed as SEEN_SUMMARY.
- **No forcing-only prediction found.** None of these papers derives the Mars period from radiative constants;
  they report it from data. The field's rival is the Thompson-Barnes / Moon oscillator, fitted per planet.
- **The observable is not the natural frequency.** Battalio and Wang quote a pseudo-period of a damped,
  noise-driven signal. On Earth T054 compared omega0^2 with Thompson and Barnes's fitted alpha mu, not with
  the spectral peak. On Mars no one has fitted alpha mu, so a test must compare with a period, and the
  period depends on damping (which carries the eddy constant k). The k-free property holds only when damping
  is weak against omega0. This must be checked before a card.
- **tau_b on Mars is short and not one number.** Radiative relaxation is of order 1-2 sols near the surface
  and varies with dust load; Mars has no single benchmark like Held-Suarez in what was read here.
  Choosing tau_b would be an AI choice unless a published Newtonian-cooling Mars benchmark is found.

## 3. Physics in words (before any number)

- Sunlight makes the equator-pole contrast; eddies eat it; radiation rebuilds it in tau_b. Same loop as Earth.
- Mars: thin air, so tau_b is short (tens of times shorter than Earth's 40 d) and the contrast is rebuilt fast;
  sigma_E is also larger (strong contrast, low stability). Both raise omega0^2, so the AI guess was "period
  much shorter than Earth's".
- **AI guess, recorded as probably wrong:** the observed period (about 20 sols) is close to Earth's 20-30 d,
  not much shorter. Either the damping on Mars is strong (then the period is set by more than omega0), or
  the relevant tau_b is longer than the surface value, or the 20-sol signal is not the same mode. This is
  the open question, not a result.
- Extreme case: if 1/tau_b is comparable to omega0, the swing is overdamped and no period appears at all.

## 4. Data shape (digits not yet used)

- Published: one pseudo-period from text (one number, no error quoted in the abstract); EOF maps in figures.
- Raw: EMARS / MACDA reanalyses (large gridded files); a download would need the owner's permission.

## 5. Next step

Find a published Mars radiative relaxation profile and an Eady growth rate on Mars radiative equilibrium,
then check whether Mars is in the weak-damping regime. Only then a question brief.

## 6. Mars values found (2026-12-16, owner: "Find Mars values")

| Quantity | Value | Source |
|---|---|---|
| Radiative time-scale, Mars | 2 to 0.05 sols | Mitchell, Montabone, Thomson and Read 2015, QJRMS (doi 10.1002/qj.2376), table of planetary parameters (citing Goody and Belton 1967) |
| Radiative time-scale, Earth (same table) | 30 to 2 days | same |
| Rossby deformation radius | 920 km (Earth 1100 km) | same |
| Baroclinic wave periods at Jezero | 2-5 sols | Sanchez-Lavega et al. 2024, arXiv 2401.12931 |
| Eady growth rate on Mars radiative equilibrium | **not found** | three searches; no Mars Held-Suarez-type benchmark with a published equilibrium profile was found either |

**Damping check, in words with the published ranges only (not a result):**
- In RC4 the swing decays at least at the rate 1/(2 tau_b), because radiation damps the contrast store.
  With tau_b at most 2 sols, that rate is at least 0.25 per sol.
- A 20-sol swing has angular frequency 2 pi/20, about 0.31 per sol.
- The decay rate is about as large as the swing frequency. **Mars is not in the weak-damping regime.**
  The observed period then depends on the damping, and the damping carries the eddy constant k.
- So the property that made T054 useful (frequency from forcing alone, no eddy constant) **does not carry
  over to Mars**. A Mars test would need k, so it would have as many free numbers as the field's fit.
- Earth, for contrast: tau_b = 40 d gives a decay floor of 0.0125 per day against a 25-day swing at
  0.25 per day, so the weak-damping reading held there by a factor of about 20.

**Decision recorded:** no Mars Test Card. The forcing-only relation stands on Earth (T054, L2) and is
expected to fail as a period predictor wherever 1/tau_b is comparable to the swing frequency. That
statement is itself a derived boundary of RC4, not a new claim. If the 20-sol Mars signal is real and
RC4 applies, the eddy feedback gF/k must nearly cancel 1/tau_b; that is a question, not a result.
