# Topic 0.11 update log

## 2026-11-30 - Wave AG1: one exponent for burns without a scale (L1)

- Topic 0.10. Code: `core/03_lanes/persistence/uet_scale_free_burn.py`, 36 physics tests, 11 mutations caught. Claim `C_SCALE_FREE_BURN`.
- Derived: If the burn is a power of the store, P = k F^m, the store decays as t^(-n) with n = 1/(m-1) for m > 1, the life left F/P tends to t/n, and an ensemble with steady births has number per unit ln F ~ F^(1-m): decay in time and abundance share one exponent.
- Limits: Topics 0.10, 0.11, 0.24. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Wave RP1: when stores on one pool last together (L1)

- Topic 0.11. Code: `core/03_lanes/persistence/uet_ripening_selection.py`, 50 physics tests, 10 mutations caught. Claim `C_RIPENING_SELECTION`.
- Derived: For stores living on one closed pool without births, a small difference grows at -c(e) dR*/de with R*(e) = P(e)/c(e): they last together if and only if a bigger store needs a richer pool (P ~ e^p, c ~ e^q: together for p > q, one takes all for p < q).
- Limits: Topics 0.11 and 0.25, author 2026-11-17 on shared behaviour. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.
