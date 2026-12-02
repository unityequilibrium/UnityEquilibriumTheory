# 0.26 update log

## 2026-12-02 - Wave FR1: the store a frame can count, and the price of widening it (L1)

- Topic 0.26, page R11 sections 10-11. Code: `core/03_lanes/observation/uet_frame_store.py`, 13 physics tests, 16 mutations caught. Claim `C_FRAME_STORE`.
- Derived: a frame counts T D of its cells; finer frames count more; Gibbs mixing gives Jaynes' T dS to one frame and 0 to the other; a reading adds T I; read-and-reset falls short by T H(M|X).
- Joins the author's frame (limits, bias, opportunity cost) to the store ledger with traces and burning.
- Field has it all (Jaynes 1992; Sagawa and Ueda 2008, 2009); no Test Card, no data.

## 2026-12-02 - Wave TR1: how much a trace of the past can hold (L1)

- Topic 0.26, page R11. Code: `core/03_lanes/observation/uet_trace_store.py`, 14 physics tests, 16 mutations caught. Claim `C_TRACE_STORE`.
- Derived: trace = store T D; ceiling = Carnot share / Tm = entropy the flow would produce (Rovelli 2022 eq. 6, identity); reached by a reversible engine; fades at 2g.
- Joins the direction of time (page R11), burning (store law) and seeing the past: one ledger.
- Field has the parts; no Test Card, no data.
