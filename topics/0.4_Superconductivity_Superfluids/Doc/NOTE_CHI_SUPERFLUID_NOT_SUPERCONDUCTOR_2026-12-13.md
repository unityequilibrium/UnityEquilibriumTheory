# Note: can UET's O(2) χ be a superconductor, and does ψ move T_c? (2026-12-13)

First Standard v2 record for topic 0.4. Physics first, in words; one derived number. AI-written, no claim, no data.
Textbook sources are named from memory [recall]: Ginzburg–Landau 1950, BCS 1957, Anderson 1963.

## 1. Superfluid or superconductor: the symmetry decides
- **In the parent action:** χ is an O(2) doublet with a **global** symmetry and potential W = ½m²|χ|² + ¼λ_χ|χ|⁴ (Theory Card §1 and §7, "Noether charge density of global O(2)").
  - This is the Ginzburg–Landau / Gross–Pitaevskii form of a **neutral superfluid**.
  - When |χ| condenses, the phase gives a massless Goldstone mode (second sound or phonon), and nothing screens a magnetic field.
- **What a superconductor needs:**
  - The condensate must carry electric charge (2e for Cooper pairs), so the symmetry is the **gauged** U(1) of electromagnetism.
  - Then the Goldstone mode is eaten and the photon gets a mass inside the material (Anderson 1963 [recall]). That is the Meissner effect, with London depth λ_L = 1/(2e|χ|√Z) in natural units [standard result].
  - A global O(2) χ cannot do this, so **χ as written describes superfluids, not superconductors.**
- **To describe a superconductor, χ would have to couple to the photon** (D_μ = ∂_μ − 2ieA_μ). That changes the action, so it is the author's decision (STANDARD §3). It is not proposed here.
- **Route B's own place for superconductivity:**
  - Route B already contains the electrons, ions and photons (Theory Card §1b), so conventional superconductivity sits there as BCS/Eliashberg.
  - Nothing new is derived; UET reproduces it because it keeps the field's matter sector.
- **The superfluid side:** T015 FAILED the lane χ = He-4 atom at tree level (sound speed 848 m/s against 233 m/s), because He II is not dilute. So the global χ is the right class but not, at tree level, the right fluid.

## 2. Does ψ move T_c? (one derived number)
- **Route B scaling:** every mass scales with s, while α moves only weakly (charge 0.010–0.012, AR1). Electronic energies (Rydberg ∝ m_e α²) therefore scale as s.
- **The phonon scale does not scale the same way:** ω_D ∝ Ry·√(m_e/M_ion), and m_p/m_e moves with charge −0.696 (NP3). So d ln(ω_D/Ry) = −½ d ln μ = **+0.348 d ln s**.
- **For a BCS superconductor with the full isotope effect** (T_c ∝ M^(−1/2), coupling λ independent of ion mass [standard]): d ln(T_c/Ry) = +0.348 d ln s.
- **At T053's 2σ drift** (|d ln s/dt| ≤ 1.24×10⁻¹⁶ per yr), T_c relative to atomic energies drifts by ≤ 4.3×10⁻¹⁷ per yr, far below any T_c measurement.
- **Reading:** ψ leaves superconductivity untouched in practice. The ratio carries route B's fixed μ charge, as the clocks do, but no material measurement can resolve it.

## 3. What is open
- **High-T_c mechanisms** (cuprates, nickelates): the field has no agreed mechanism, and UET adds nothing. Route B is flavour-blind and global, so it cannot select a pairing channel.
- **The topic's question** "does UET's χ explain superconductivity?" has the answer: not as written. χ is the superfluid class, and charging it would mean a change to the action.
- Not UET-distinct.
