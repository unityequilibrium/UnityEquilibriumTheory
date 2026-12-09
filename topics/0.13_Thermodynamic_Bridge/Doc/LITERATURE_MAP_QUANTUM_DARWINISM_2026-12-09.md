# Field map: quantum Darwinism, how a record reaches many observers (topic 0.13, 2026-12-09, reading only)

Author (chat 2026-12-09): "แผนที่ Darwinism", after waves SD1-SD3 (Sun, one bit, entangled qubit).
Question: the author's "what reaches us later" was read as I. The field has a theory of how information about a system
reaches observers through its environment. What does it say, what was measured, and how does it join SD1-SD3?
No code, data, card or claim. Sources: [abstract] = abstract read 2026-12-09; [snippet] = search excerpt only;
[recall] = memory, not reread; [title] = title seen in a reference list.

## 1. The model

- **Zurek 2009**, Nature Physics 5, 181 (arXiv 0903.5082) [abstract]: quantum Darwinism is the proliferation in the
  environment of many records of selected ("pointer") states of a system. A single quantum state is fragile; many
  correlated copies are robust, which is how the classical world appears; effective wave-packet collapse follows.
- The quantity is the mutual information I(S:F) between the system S and a fragment F of the environment [recall]:
  - a small fragment already holds almost all of the classical information, I(S:F) close to H(S): the
    "classical plateau";
  - the remaining H(S), up to 2 H(S), is reached only when nearly the whole environment is captured: that part is
    entanglement and no local observer can read it;
  - redundancy R = 1 / f, with f the smallest fraction of the environment that carries the plateau value.
- **Blume-Kohout & Zurek 2004** (quant-ph/0408147) [snippet]: information lost to an environment can be stored
  redundantly or encoded only in entangled, global form; which happens depends on the dynamics.
- **Zwolak, Quan & Zurek 2009/2010** (arXiv 0911.4307) [snippet]: redundancy survives a mixed (non-ideal) environment,
  reduced but present.

## 2. The case closest to the Sun (wave SD1)

- **Riedel & Zurek 2010**, PRL 105, 020404 (arXiv 1001.3419) [abstract]: an object lit by black-body light. The quantum
  mutual information between the object and its photon environment shows fast, extensive proliferation, with
  redundancies orders of magnitude above earlier models. The example in the body, a dust grain in sunlight reaching a
  very large redundancy within about a microsecond [recall], is not checked.
- So the readable part of sunlight (SD1's I) is, in this theory, the set of redundant records about the objects the
  light has touched, each copy carrying at most the object's classical information.

## 3. Measured

- **Ciampini et al. 2018**, PRA 98, 020101(R) (arXiv 1803.01913) [abstract]: photonic cluster states; correlations
  inside the environment change whether objectivity emerges.
- **Unden et al. 2019**, PRL 123, 140402 (arXiv 1809.10456) [abstract]: a nitrogen-vacancy centre (S) with several
  nuclear spins (E); under decoherence of S, redundant information is imprinted on E, a consensus of the spins about S.
- **Chen et al. 2019**, Science Bulletin 64, 580 [title]: photonic quantum simulator.
- **Zhu et al. 2025**, Science Advances (arXiv 2504.00781) [abstract]: superconducting circuits; branching states and
  the saturation of quantum mutual information (the plateau) observed.

## 4. How it joins SD1-SD3 (AI reading, for the author to judge)

- SD3 computed I(S:E) for the whole environment and found up to 2 ln 2. Quantum Darwinism splits that I:
  up to ln 2 is classical and copied into many fragments (readable by many observers); the excess over ln 2 is the
  global entanglement no single observer can read. SD3's "excess is entanglement" is the same statement.
- "What reaches us later" then has a sharper form: what one observer gets is the plateau, at most H(S), from one
  fragment; many observers get the same value from different fragments. It is not the whole I.
- Quantum Darwinism is about I only. It says nothing about Sigma or D, and ideal models copy records with no energy
  exchange. Whether making redundant records has a thermodynamic cost (Sigma, D) is open in this map; work on the
  thermodynamics of quantum Darwinism may exist and has not been read.
- Not UET-distinct: standard decoherence theory. It matches the author's "information is state values that changed,
  always on a carrier": each record is a change in a fragment of the environment.

## 5. Next (questions, not decisions)

1. Compute I(S:F) against fragment size in the SD3 model (code exists): is there a plateau at ln 2, and how large is the
   redundancy? The exchange coupling of SD3 may not make good records (energy exchange rather than pure dephasing);
   that is itself a result.
2. Read the field's work on the energy cost of redundant records, to join quantum Darwinism to Sigma and D.
3. Read Riedel & Zurek 2010 in full for the sunlight numbers.
