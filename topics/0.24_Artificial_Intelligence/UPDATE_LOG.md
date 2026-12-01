# Topic 0.24 update log

## 2026-12-01 - Wave NV1: what news of a given age is worth to a store (L1)

- Topics 0.14 and 0.24, page R7. Code: `core/03_lanes/observation/uet_news_value.py`, 60 physics tests, 30 mutations caught. Claim `C_NEWS_VALUE`.
- Derived: square-root bound, date of expiry, harm of believing old news, store law with news, refreshing, agreement expiry.
- Joins delay (observation layer), burn (store law) and living together (agreements).
- Field has the parts; no Test Card, no data.

## 2026-11-30 - Wave EQ1: one measure of distance, another of upkeep (L1)

- Topic 0.14. Code: `core/03_lanes/persistence/uet_one_measure.py`, 55 physics tests, 10 mutations caught. Claim `C_ONE_MEASURE`.
- Derived: The registered layer 3 has an exact distance to balance, V = h(R, R1*) + F_1 h(n_1, n_1*) + sum F_j n_j, whose rate is -(delta + a_1 F_1 n_1*)(R - R1*)^2/R - sum a_j F_j n_j (R_j* - R1*).
- Limits: Topic 0.14. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-11-30 - Wave AG1: one exponent for burns without a scale (L1)

- Topic 0.10. Code: `core/03_lanes/persistence/uet_scale_free_burn.py`, 36 physics tests, 11 mutations caught. Claim `C_SCALE_FREE_BURN`.
- Derived: If the burn is a power of the store, P = k F^m, the store decays as t^(-n) with n = 1/(m-1) for m > 1, the life left F/P tends to t/n, and an ensemble with steady births has number per unit ln F ~ F^(1-m): decay in time and abundance share one exponent.
- Limits: Topics 0.10, 0.11, 0.24. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.
