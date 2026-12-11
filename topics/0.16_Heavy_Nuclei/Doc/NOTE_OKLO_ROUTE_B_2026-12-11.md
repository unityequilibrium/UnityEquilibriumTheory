# Note: the Oklo natural reactor bounds ψ in route B about ten times more tightly than the clocks

> Topic 0.16 · Claude, 2026-12-11 (autonomous mode) · no claim, no card (a constraint, not a test)
> Source: Flambaum & Wiringa 2008 (arXiv 0807.4943), read as a WebSearch excerpt. Cross-checks: arXiv 1406.7394 and 2508.07266, also excerpts.

## Physics in words
- About 1.8 billion years ago a uranium deposit at Oklo (Gabon) ran as a natural fission reactor. The samarium isotopes it left show that one neutron-capture resonance of ¹⁴⁹Sm, near 0.1 eV, sat at the same energy then as now, to within a fraction of that energy.
- That resonance is an excited level about 8 MeV up in a nucleus whose potential well is about 50 MeV deep. A change in the quark masses relative to the QCD scale (X_q = m_q/Λ_QCD) moves the well, so the 0.1 eV level moves by ~10 MeV × δX_q/X_q. The amplification is about 10⁸.
- The field's result: |δX_q/X_q| < 4×10⁻⁹ over 1.8 Gyr (0807.4943).

## Route B's link (charges from AR1 / C_ALPHA_ROUTE_B)
- In route B, ψ moves X_q with charge 7/9, so δln X_q = (7/9) δln s.
- α moves too, but with charge 0.011. Its effect on the resonance is about 10⁻³ of the X_q effect (the α sensitivity of ~1 MeV is [recall]), so it is neglected.
- **Bound:** |δln s| < 4×10⁻⁹ / (7/9) = **5.1×10⁻⁹** between 1.8 Gyr ago and today.
- As a time average: |⟨d ln s/dt⟩| < 2.9×10⁻¹⁸ per year.

## Comparison with today's clocks (T053, L2)
- T053 measures today's drift: d ln s/dt = (4.7 ± 3.9)×10⁻¹⁷ per year, with a 2σ range of −3.0×10⁻¹⁷ to 1.24×10⁻¹⁶.
- If the drift had been constant for 1.8 Gyr, T053's central value would shift X_q by 6.6×10⁻⁸, which is **16 times** the Oklo bound. Both 2σ ends would also exceed it, by 10× and 43×.
- So Oklo's time average is about ten times tighter than the clocks. It is consistent with zero drift, as T053 is, and it adds the constraint that ψ has hardly moved over the last 2 Gyr.
- **The two measure different things:**
  - The clocks give today's rate.
  - Oklo gives the net change over 1.8 Gyr.
  - A ψ that oscillates or reverses could satisfy Oklo while still drifting today. The comparison above assumes a monotonic history (AI assumption).

## Status
- **Not UET-distinct.** The field already uses Oklo to bound X_q. The only UET input is route B's fixed charge (7/9), which turns the field's X_q bound into a bound on s.
- **Not a Test Card.** Comparing a bound with a bound has no PASS/FAIL that a non-zero UET number could fail, because route B fixes no drift size (T052 removed the ψ history).
- **Next possible use:** if a future author choice or derivation gives ψ a history (for example ψ as dark energy with g_c > 0), Oklo is the strongest existing check on it, stronger than the clocks.
