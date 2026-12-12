# Field map: ultralight scalar dark matter that couples like a dilaton (for "dark matter = oscillating ψ")

> Topic 0.1 · Claude, 2026-12-12 (autonomous mode; author: "Yes, field map") · STANDARD §16.1 · no claim, no card
> Follows core/NOTE_WHAT_DARK_MATTER_CAN_BE_2026-12-12.md, route (A). Sources were read as WebSearch excerpts and abstracts.
> No exclusion plot has been read, so no bound value from a plot is quoted here.

## 1. The field's model
- **Field:** a light scalar φ makes up all of the dark matter. It oscillates as φ(t) = φ₀ cos(m t), with φ₀ = √(2ρ_DM)/m. It couples linearly to the Standard Model.
- **Couplings** (Damour–Donoghue, used by every search): five dimensionless charges.
  - d_e: the photon, so α.
  - d_me: the electron mass.
  - d_g: the gluons, so Λ_QCD.
  - d_m̂ and d_δm: the quark masses.
  - Normalisation: κφ with κ = √(4πG).
- **The field treats the charges as free.** Each experiment bounds one combination.
- **Main references:**
  - Arvanitaki, Huang & Van Tilburg 2015 (1405.2925): the clock-search framework.
  - Sibiryakov, Sørensen & Yu 2020 (2006.04820): a *universally* coupled scalar, coupling to every massive particle. BBN gives the strongest bound over most masses. The bound grows or weakens depending on the phase of the oscillation during BBN.

## 2. Who measures what (excerpts; bound sizes are not quoted)

| Experiment | What it compares | Charges it bounds | Mass range (eV) | Source |
|---|---|---|---|---|
| Yb⁺ E3/E2 and E3/Sr (PTB, 2023) | optical vs optical | d_e only (k_α 6.95 and 6.01) | 10⁻²⁴ – 10⁻¹⁷ | 2301.03433, PRL 130 253001 |
| BACON Al⁺/Yb, Yb/Sr (2021) | optical vs optical | d_e | — | Nature 591 (2005.14694) |
| Sr / Si cavity / H maser (2020) | optical, cavity, microwave | d_me (via f_H/f_c), d_e | 10⁻²¹ – 10⁻¹⁶ | 2008.08773 |
| cavities and GPS clocks (2023) | separated in space and time | \|d_me − d_g\| | 10⁻¹⁹ – 2×10⁻¹⁵ | 2312.13723 |
| MICROSCOPE | free fall of two materials | material-dependent combinations | the range λ ≥ 10⁸ m covers m ≤ 2×10⁻¹⁵ | T051 (route B, L2) |
| BBN | n/p freeze-out and binding energies | the universal coupling and its combinations | most of the range | 2006.04820; quadratic couplings 2211.09826 |
| Clocks in low orbit (forecast, 2026) | — | d_me: can only reach MICROSCOPE level and come within 2× of BBN | — | 2601.16259 |

- **Field consensus (excerpts):**
  - For a coupling that touches everything, BBN and MICROSCOPE are the strongest.
  - Clocks win only for photon couplings at very small masses.
- **Natural size:** current d_me bounds are about 10⁶ above "natural" values (2507.12514, excerpt).
- **Mass limits from structure** (fuzzy dark matter): m ≳ 10⁻²⁰ eV from Lyman-α and dwarf galaxies [recall, not read].

## 3. Where route B sits in this map (AI mapping, AI_FROM_FIELD)
Route B fixes the ratios among the charges. Everything moves with one d_s:

| Charge | Route B | Origin |
|---|---|---|
| d_me = d_m̂ (all fermion masses, the vev) | d_s | vev carries ψ (author 2026-12-11) |
| d_g (Λ_QCD) | (2/9) d_s | X_q charge 7/9 (AR1) |
| d_e (α) | ≈ 0.011 d_s | AR1, threshold running |

- **The field's nearest model is Sibiryakov et al.'s universally coupled scalar.**
- **It is not the same:**
  - In a strictly universal coupling, every mass moves with α fixed. Then every dimensionless clock ratio stays still, and only free fall and BBN see the field.
  - Route B differs because Λ_QCD moves only 2/9 as fast and α moves a little. **So clocks see route-B ψ, and they see it with fixed ratios.**
- **Strength from MICROSCOPE (T051):** α_force ≈ 1.4×10⁻¹¹ gives β_s ≈ 8.8×10⁻⁶. In the DD normalisation, d_s ≈ √2 β_s ≈ 1.2×10⁻⁵. This conversion is an AI step that has not been checked against a paper.

## 4. A handle that could separate UET from the field (words, no calculation yet)
- **Two kinds of clock comparison see different charge combinations:**
  - optical vs optical sees d_e only;
  - optical vs cavity or microwave sees d_me − d_g and the quark terms.
- **With free charges** (the field's model), the ratio between these two signals is free.
- **In route B** it is fixed. Rough size from the T053 responses: E3/Cs responds −0.792 per unit d ln s, while E3/E2 responds about 0.011 × 6.95 ≈ 0.076. So the ratio is **about 10, with a fixed sign**.
- **Today's data are null.**
  - So the handle cannot test UET yet.
  - It still does one thing: it turns all the data into a bound on **one** d_s(m), combined across experiments. The field cannot do this, because its charges are independent.
- **If a signal is ever seen in one kind of clock,** route B fixes how large it must be in the other kind. That would be a real `BLIND_PREDICTION`.

## 5. What is open
- m_ψ comes from μ2/k in the action. It is not fixed.
- Does the oscillation give the right ρ_DM? This depends on the starting misalignment, which is not known.
- **BBN:** for route B the coupling is nearly universal, so the bound in 2006.04820 should come close to applying. Its value has not been read.
- **The handle needs its own brief (STANDARD §16.2)** before any card. B1: the field has no fixed-ratio model of this kind (search further before claiming that). B3: data are null, so only a CONSTRAINT card is possible.

## 6. Next step (AI proposal)
Read the BBN bound from 2006.04820 and the d_e and d_me curves from 2301.03433 and 2008.08773. Then turn them into one curve d_s(m) for route B. That curve would show which measurement limits dark-matter ψ at each mass. This needs reading the figures; ask before any download.
