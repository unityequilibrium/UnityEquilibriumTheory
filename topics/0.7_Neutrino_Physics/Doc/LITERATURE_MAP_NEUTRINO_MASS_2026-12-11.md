# Field map: neutrino mass, and where route B touches it

> Topic 0.7 · Claude, 2026-12-11 (autonomous mode; author's agenda step "field map of the mass mechanism") · STANDARD §16.1 · no claim, no card
> Sources were found with WebSearch and read only as search excerpts; the numbers are the papers' own, quoted through the excerpts. Values marked [recall] are from memory.

## 1. What the field has measured
- **Oscillations:** two mass splittings and three mixing angles are measured; the ordering and the CP phase are still open (global fits such as NuFIT; version 6.0 not read here [recall]).
- **Oscillation floor on Σm:** about 0.059 eV for normal ordering and 0.10 eV for inverted ordering (quoted in DESI 2025, arXiv 2503.14744).
- **Direct mass (KATRIN):** m_ν < 0.45 eV at 90% CL from 259 days of data (Science 388, 180, 2025). Data taking ended October 2025 after 1000 days (MPIK report).
- **Cosmology (DESI DR2 BAO + CMB, ΛCDM):** Σm < 0.0642 eV at 95%. With effective masses allowed to go negative, this is a **3.0σ tension** with the normal-ordering floor (2503.14744).
  - In w0waCDM the bound relaxes to 0.163 eV, consistent with both orderings.
  - Later work relaxes it in other ways: SPT-3G + Planck gives < 0.11 eV (2601.16277); invisible neutrino decay gives < 0.23 eV (2601.04312).

## 2. The field's mass mechanisms (names; parameters not read)
- **Dirac masses:** tiny Yukawa couplings to right-handed neutrinos.
- **Seesaw type I/II/III:** heavy states give m_ν ≈ m_D²/M (Weinberg operator); the neutrinos are Majorana.
- **Radiative masses:** for example the Zee and scotogenic models.
- **Mass-varying neutrinos (MaVaN):** the neutrino mass depends on a dark-energy scalar (Fardon, Nelson & Weiner, JCAP 0410:005, astro-ph/0309800). The original model has a linear instability with an imaginary sound speed (astro-ph/0506663).

## 3. Where UET touches this (AI derivation in words; no calculation)
- Route B (Theory Card, amended 2026-12-10) gives every Standard Model fermion the mass m_f s(ψ). Within the Standard Model a neutrino has no mass, so how it gets one is **not fixed by the action**.
- **The ψ charge of the neutrino mass depends on the mechanism:**
  - Dirac mass through s(ψ): charge 1, the same as the electron.
  - Type-I seesaw with M_R free of ψ: charge 2 (m_D² s²/M_R).
  - Seesaw with M_R also scaled: charge 1.
  - Which one applies is a question about the theory's structure (is M_R a mass that carries ψ?). It is not a parameter value.
- **The junction: in route B, the neutrino mass can change only together with the electron mass.**
  - Δln m_ν = q_ν Δln m_e, with q_ν = 1 or 2.
  - The field's CMB + BAO fits allow an electron-mass change of about 1% between recombination and today. DESI DR2 even prefers m_e(rec)/m_e,0 = 1.0101 ± 0.0046 (2504.09136); ACT DR6 + DESI DR2 gives 1.0081 ± 0.0046 (2508.09025).
  - So the neutrino mass can change by at most about 1–2% over the same interval in route B. (A change in α at the same time is 56–70 times smaller in route B and is ignored here.)
- **What this means for the DESI Σm tension:**
  - A change of 1–2% cannot close a 3σ gap. Mass-varying neutrinos of MaVaN size are **ruled out inside route B**, because their mass would drag the electron mass with it.
  - So route B can ease the tension only through the expansion history (a w0wa-like ψ background). That route is the field's own w0waCDM result (bound 0.163 eV), not UET-distinct.
  - The clocks give a second check: today's drift |d ln s/dt| is at most about 1.2×10⁻¹⁶ per year (T053, 2σ). That is negligible for neutrino masses today.
- **Sign (AI reading):** if the DESI preference for a heavier early electron is real, route B also makes early neutrinos 1–2% heavier (q_ν = 1–2). That adds slightly to the suppression of structure, which is the wrong direction for easing the bound. The size is negligible either way.

## 4. Summary
| Item | Status |
|---|---|
| Does the field answer the mass mechanism? | No. It is still open (Dirac vs Majorana, ordering). |
| What UET says | Route B ties neutrino-mass variation to electron-mass variation (charge 1 or 2). MaVaN-size variation is ruled out. |
| UET-distinct? | No. Coupling the neutrino to the same scalar as the electron is a known class of models. Route B removes the freedom to couple them separately. |
| Card possible? | No. There is no measured target that differs from the field. |

## 5. Open questions
1. Does the heavy Majorana mass M_R carry ψ? This structural question decides q_ν. It belongs to the author or the theory, not to the data.
2. If the author wants to proceed, a short brief could test a fixed q_ν with the DESI fits for m_e and Σm together. With a ~1% bound on Δm_e, however, no difference from ΛCDM is expected (forecast below 2σ). Per §16.2 B3, no card.

## 6. Author decision (2026-12-11)
- Author in chat: M_R "carries ψ" (choice "Yes, carries ψ").
- So q_ν = 1 for both Dirac and seesaw masses, the same as the electron. In route B, m_ν/m_e does not move with ψ, and every lepton mass moves together. This matches the author's earlier "masses scale together" (2026-12-09).
- Consequence: the neutrino mass changes exactly as m_e does. The about 1% m_e bound from CMB + BAO is therefore also the bound on the neutrino mass since recombination. A test of the neutrino mass through ψ adds nothing beyond the m_e fits.
- Recorded in core/AUTHOR_PROPOSITION.md §4.
