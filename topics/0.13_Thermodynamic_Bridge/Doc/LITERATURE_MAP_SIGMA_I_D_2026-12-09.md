# Field map: are Σ, I and D real quantities in physics? (topic 0.13, 2026-12-09, reading only)

Author (chat 2026-12-09): "ต้องลองศึกษาเพิ่มได้ไหม ... ไม่รู้ว่ามันมีในสมการการคำนวณจริงๆหรือเปล่า ถ้ามันมี ... ก็น่าจะเป็นคนละมุมกัน".
Question: do entropy production Σ, the readable part I and the leftover potential D appear in the field's own equations and
measurements, or only in UET's wording? No code, data, card or claim.
Sources: [abstract] = abstract read 2026-12-09; [recall] = memory, not reread; [title] = title seen in a reference list.
Follows `Doc/MAP_INFORMATION_ENERGY_MASS_SI_2026-12-09.md` section 4, item 1.

## 1. The decomposition is the field's own

- **Esposito, Lindenberg & Van den Broeck 2010**, New J. Phys. 12, 013013 (arXiv 0908.1125) [abstract]: an exact classical
  and quantum expression for the entropy production of a system in contact with finite reservoirs that start in canonical
  equilibrium. The total entropy of system plus reservoirs is conserved; the system's entropy production is always positive
  and is "a direct measure of the system-reservoir correlations". The explicit form Σ = I(S:R) + D(ρ_R || ρ_R^eq) is in
  the body of the paper [recall]; the repository's `C_R3_TRACE_RECORD_PLUS_POTENTIAL` uses the same split.
- **Ptaszyński & Esposito 2019**, Phys. Rev. Lett. 123, 200603 (arXiv 1905.03804) [abstract]: for small systems coupled to
  extended baths, Σ is "predominantly caused by the displacement of the environment from equilibrium" (D) rather than the
  system-environment mutual information (I). I is bounded from above by the Araki-Lieb inequality and does not grow with
  time; Σ does. Checked with exact numerical system-environment dynamics.
  Agrees with R3's statement that D dominates at long times.

So the three quantities are not UET words: Σ is the standard entropy production, I is mutual information, D is relative
entropy (the free energy T·D still to be used). Σ = I + D is an identity of the field.

## 2. Measured, not only calculated

- **Bérut et al. 2012**, Nature 483, 187 [abstract]: a one-bit memory made of one colloidal bead in a double-well trap;
  the mean heat to erase one bit approaches the Landauer bound kT ln 2 for slow erasure. Information appears in a heat
  measurement.
- **Toyabe et al. 2010**, Nature Physics 6, 988 [title]: information-to-energy conversion with feedback, generalized
  Jarzynski equality. Measurement information turned into work.
- Szilard-engine and feedback-trap experiments (Koski et al. 2014; Jun, Gavrilov & Bechhoefer 2014) [recall].
- Review: Parrondo, Horowitz & Sagawa 2015, "Thermodynamics of information", Nature Physics [recall].

What is measured: heat and work in small systems (one particle, one electron box), from which Σ and the information terms
follow. Separating I from D directly in a large system has not been measured, as far as I know [recall].

## 3. What this means for the author's question (AI reading, for the author to judge)

- The author's three phrases map to three field quantities that exist in real equations and experiments:
  "using energy writes information" → Σ (total written); "what reaches us later" → I (readable part);
  "potential difference" → D (leftover potential). "Different angles of one thing" matches the field: Σ = I + D.
- The field adds two facts the author did not state: I is small and stops growing; D carries most of Σ over time.
  If "information" is the readable record, it is a small, bounded share; if it is the whole trace, it is Σ.
- Not UET-distinct: this is standard non-equilibrium thermodynamics. UET's gain, if any, is using the same three
  numbers as its store ledger (T·D store, T·Σ burn) across systems; not yet measured.

## 4. Next (questions, not decisions)

1. Compute Σ, I and D side by side for one real system (for example the Sun's light leaving into space, or a cooling
   body), to see their sizes and how each changes in time. Needs a model of the environment; AI choices to be stated.
2. Read the full text of Esposito et al. 2010 to confirm the exact form and conditions (finite reservoirs starting in
   equilibrium; whether it holds for the open universe the author means).
