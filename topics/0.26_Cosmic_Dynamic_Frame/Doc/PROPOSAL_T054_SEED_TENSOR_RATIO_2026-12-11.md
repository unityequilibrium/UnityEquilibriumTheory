# Question brief T054: r from the 4π seed (blind prediction for future data)

> **Topic 0.26** · Claude drafted this 2026-12-11 (author in chat: "Draft r card") · STANDARD §16.2 · status: **APPROVED by the author in chat on 2026-12-11 ("Approve T054"), role AUTHOR; brief and criteria approved together, before any judging data exist**
> **This file is the preregistration.** The numbers and criteria below were frozen at commit a2fa11539 and approved without change. Data that can decide the question do not exist yet.

## A. Question
- **A1.** In the Λ line built on the author's choices (one universe, only differences of vacuum energy, Λ set after the last drop, horizon = what can be seen), the 4π count fixes N* at one slot per Planck area. If inflation is Starobinsky-type, does the measured tensor-to-scalar ratio r fall in the band that N* gives?
  - Claim: `C_SEED_TENSOR_RATIO` (L0)
- **A2.** Field maps:
  - `Doc/LITERATURE_MAP_HORIZON_SLOTS_2026-12-09.md` and the 2026-12-11 n_s section of the same file
  - `LAMBDA_LINE_SUMMARY_2026-12-09.md`
- **A3.** Who made each mapping:
  - μ = 1 comes from the **author's** one Planck sphere (HE1 reading).
  - N* = 53.68 to 54.83 comes from RH1 and SC1 (`C_SEED_REHEATING`, L1). This is **AI_FROM_FIELD**: Padmanabhan's count.
  - The inflation model is Starobinsky or Higgs, i.e. α-attractor with α = 1, so r = 12/N*² and n_s = 1 − 2/N*. This is an **AI choice**, declared before any data exist. Other α are not covered, and none may be substituted after a FAIL.

## B. Before the data
- **B1. Has the field already answered this?** No.
  - The field leaves N* free at about 50–60 because the reheating history is unknown.
  - No experiment has measured r at this size yet. The current 95% limit is r < 0.036 (BK18, as used in SR1), far above the band.
- **B2. Rival model:** Starobinsky with N* free in 50–60 gives r = 0.0033 to 0.0048 and n_s = 0.960 to 0.967.
- **B3. Discrimination forecast:**
  - **UET's band:** r = 0.00399–0.00416 and n_s = 0.96274–0.96353.
  - **Against the rival, weak:**
    - With σ(r) ≈ 0.001 [recall: target of LiteBIRD-class experiments], r alone fixes N* only to about ±6.
    - With σ(n_s) ≈ 0.002 [recall: target of next-generation CMB], n_s fixes N* to about ±3.
    - Telling N* = 53.7 apart from 50 or 60 is therefore about 1–2σ, which is **below 2σ**.
  - **Against other inflation classes, strong:**
    - Polynomial attractors and models with r ≲ 10⁻⁴ predict r far below the band.
    - Chaotic φ² is already excluded.
  - **How the card is labelled:**
    - A PASS is **not UET-distinct** from Starobinsky with N* free. It counts only as a consistency check of the joint (Λ, inflation) count.
    - A FAIL is decisive for the joint combination.
- **B4. Data shape:**
  - The first release with σ(r) ≤ 0.002 gives one number with an interval, plus n_s from the same release or its standard combination.
  - Candidates [recall]:
    - BICEP Array / Keck later releases
    - Simons Observatory
    - LiteBIRD
  - The data are not yet released, so this is truly blind.
- **B5. Independence:**
  - Nothing is fitted to r.
  - The DESI-led tension in n_s is already recorded (2026-12-11). It is not used here.

## C. Criteria (frozen)
- **Judged data set:** the first peer-reviewed or collaboration release whose quoted 1σ uncertainty on r is ≤ 0.002, using its baseline ΛCDM + r result. This choice is the AI's.
- **PASS:** r is detected (lower end of the 95% interval > 0), and the 95% interval contains some part of [0.00399, 0.00416].
- **FAIL:** either
  - the 95% interval lies wholly outside [0.00399, 0.00416], or
  - the 95% upper limit is < 0.00399.
- **INCONCLUSIVE:** otherwise. This includes an upper limit above 0.00416 with no detection, which is the situation today.
- **Reported, not judged:** the same release's n_s against [0.96274, 0.96353].

**What each outcome would mean**
- **FAIL:** the combination of μ = 1, the attractor class and α = 1 is wrong.
  - The fault lies with the added assumption (α = 1) or with the author's one-slot count.
  - It does not lie with the parent action's field equations.
  - No rescue by changing α (STANDARD §16.4).
- **PASS:** the joint count survives, as free-N* Starobinsky would too.
- **INCONCLUSIVE:** wait for the next release.

## D. What this card cannot do yet (record question for the author)
- The Test Card JSON needs every `data_id` to be in `docs/standard/data_manifest.json`, which holds only files that exist, with a sha256 hash. Data that are not yet released cannot be registered.
- So this brief is the preregistration. The card JSON (T054) will be written from it, unchanged, once the judged release exists.
- Adding a "future data" entry type to the manifest would be a new mechanism, so it needs the author's approval. It is not done here.
