# Topic 0.14 update log

## 2026-12-02 - Wave HB1: when a new house is born (L1)

- Topics 0.14 and 0.26, page R13; theory problem 3. Code: `core/03_lanes/observation/uet_house_birth.py`, 7 physics tests, 8 mutations caught. Claim `C_HOUSE_BIRTH`.
- Derived: birth at Ra/Ra_c = 1 (growth beats fading); born rolls carry Nu = 1 + 2(r-1)/r; strength ~ (r-1)^1/2; Ra_c = 27 pi^4/4; rolls end at 470/19.
- Joins D13 (stay alive) and HS1 (die): born, live and die in one ledger; behaviour = energy through rises at birth.
- Field has it (Rayleigh, Lorenz 1963); 'most burning wins' disputed (Meysman and Bruers 2010 against); no card.

## 2026-12-01 - Wave NV1: what news of a given age is worth to a store (L1)

- Topics 0.14 and 0.24, page R7. Code: `core/03_lanes/observation/uet_news_value.py`, 60 physics tests, 30 mutations caught. Claim `C_NEWS_VALUE`.
- Derived: square-root bound, date of expiry, harm of believing old news, store law with news, refreshing, agreement expiry.
- Joins delay (observation layer), burn (store law) and living together (agreements).
- Field has the parts; no Test Card, no data.

## 2026-12-01 - Wave PS1: the store a boundary holds (L1)

- Topics 0.9 and 0.14, page R6. Code: `core/03_lanes/open_system/uet_pair_store.py`, 82 physics tests, 21 mutations caught. Claim `C_PAIR_STORE`.
- Derived: boundary stores of a hierarchy, local burn, environment balance, usable part and late message, size in equilibrium, help and harm.
- Gives the range in which the stores of OS1 and OS2 may be added.
- Field has the parts; no Test Card, no data.

## 2026-12-01 - Wave OS2: hits that depend on the store, a hit as a meal (L1)

- Topic 0.14, step R5. Code: `core/03_lanes/persistence/uet_store_network.py`, 66 physics tests, 29 mutations caught. Claim `C_L3_STORE_NETWORK`.
- Derived: balance with E[l(F)]; takers and taken; one pool and one sink keep one type; sink powers; trace as a store; negative heat capacity.
- Led by an exploration on published salmon means (seen data, no test).
- Field has the parts; mapping untested; no Test Card.

## 2026-12-01 - Wave OS1: one store law, food and sink in one threshold (L1)

- Topic 0.14, steps R3F and R3G. Code: `core/03_lanes/persistence/uet_one_store.py`, 106 physics tests, 30 mutations caught. Claim `C_L3_ONE_STORE`.
- Derived: one threshold; earlier store waves as cases; sum of lives; crowd on one sink; own-use ceilings; rows.
- Scope notes added to C_L3_ENTROPY_DIVIDER and C_L3_ENTROPY_CHAIN (exported work). R3C, R3D noise results and R3E stay L0.
- Field has the parts; mapping to real systems untested; no Test Card, no data.

## 2026-12-01 - Wave HS1: an occupant of a house that is itself a store (L1)

- Topic 0.14, step R2. Code: `core/03_lanes/persistence/uet_house_store.py`, 134 physics tests, 25 mutations caught. Claim `C_L3_HOUSE_STORE`.
- Derived: fixed draw on a house store (threshold 1/2 from the risk at birth), rivals, ceiling F + g D, cost of old information.
- Corrected: above the threshold there are two points where no rival gains alone, not one (sandbox page R2C).
- Neighbouring results exist in four fields; mapping to real systems untested; no Test Card, no data.

## 2026-11-30 - Wave EQ1: one measure of distance, another of upkeep (L1)

- Topic 0.14. Code: `core/03_lanes/persistence/uet_one_measure.py`, 55 physics tests, 10 mutations caught. Claim `C_ONE_MEASURE`.
- Derived: The registered layer 3 has an exact distance to balance, V = h(R, R1*) + F_1 h(n_1, n_1*) + sum F_j n_j, whose rate is -(delta + a_1 F_1 n_1*)(R - R1*)^2/R - sum a_j F_j n_j (R_j* - R1*).
- Limits: Topic 0.14. See the claim note for the rest.
- Field results reproduced where they exist; no Test Card, no data.

## 2026-12-03 - Field map: the house threshold gamma = 1/2 across three systems

- Question: does the HS1 threshold (fixed draw on a refilling house that dies empty) carry to fisheries, insecure forest tenure and parasites? Note: `Doc/LITERATURE_MAP_HOUSE_THRESHOLD_2026-12-03.md`.
- Finding: none of the three meets the four conditions. Fisheries and forests have adaptive managers (Clark 1973; Bohn and Deacon 2000: ownership risk acts as a higher discount rate), which HS1 itself says never eat the house. Obligate killers and phage lysis follow a marginal-value rule on a host that does not refill (Ebert and Weisser 1997; Wang 2006).
- The direction (higher day-one risk, faster use) matches all three fields. The mapping of gamma to a real system is still an AI guess; no card.

## 2026-12-03 - Gamma line closed by the author

- One more search (schistosomes in snails, Civitello et al. 2020): the host refills its reserve, but intake saturates with reserve density and the host dies through damage, so the fixed-draw conditions fail again.
- Author closed the line in chat ("Close it"). `C_L3_HOUSE_STORE` stays L1 with the field-map result in its note.

## 2026-12-23 R16: one thing in many layers (L0)
- Author's question: everything sits in many systems at once and moves with them; what does each layer really do? Worked on one iced coffee, with textbook numbers.
- Usable energy: electricity 52.7 kJ, hot water 4.8, iced coffee 2.2. Motion round the Sun carries 3400 times the electricity and can do nothing: all moves together.
- The turning Earth: 2e-4 of the swirl in the cup, 1.7 of a storm. Three questions read any layer: shared or different, how large, how fast (C_L3_FREE_FALL_FREEDOM, C_MOTION_STORE, page R3D).
- Next: layers of similar speed, where they cannot be thought apart; and the effect of many small systems on the larger one.

## 2026-12-23 R17: layers of nearly one speed; what time do I wake up (L1 law, L0 numbers)
- NY1 (C_NEAR_LAYERS): held if and only if |d| <= K, else slip sqrt(d^2 - K^2); a far layer leaves K^2/(2 d); equal pulls half a turn apart hold nothing.
- Two that pull each other go at a rate of neither; many small ones carry a large one once n k > K; a joined pair is one thing to the next level.
- Body clocks in 1.5 lux (Wright 2001, seen data): one number, +-0.29 h, gives six slipping people within 0.043 h rms (0.134 if the day did nothing) and who was held; slope 13.3 against 11.1.
- Sun against society: weight of the Sun 0.95 in the country, 0.38 in large cities, if society's time is fixed in the zone; another data set speaks against that.
- Next: unseen data for the law; where the pull comes from.

## 2026-12-23 Review: how far can systems within systems be computed, and where to begin (no calculation)
- Fourteen works read, partly through summaries: Santa Fe (Flack, Krakauer, Bettencourt and West, Yang and Kempes, Wolpert), Bar-Yam, Ostrom's rules tested, limits of prediction, model size, whole economies.
- All data at once does not pay: 12942 variables beat 4 only slightly (Salganik 2020); detail that interacts makes answers less certain (Puy 2022).
- Large systems can be computed when flows are counted and few numbers are fitted. Data on relations are what is missing most.
- Seven rules for the scope; first scope proposed: the work of one organisation, three layers, public logs of real work. Rival: queueing theory.
- Next: the author chooses the scope; then the shape of the logs, unseen numbers kept unseen.

## 2026-12-23 R18: work in one organisation (sandbox, no claim, no data opened)
- Scope chosen by the author. Work waits because it is not passed on, because those free cannot do it, or because there are too few people.
- Three simulated organisations with the same mean wait (60 min) need three different remedies; the wrong one hardly helps.
- Counting at each instant who is free misleads (46 of 61 min blamed on too few people where sharing one line leaves 1.6): an idle hour cannot be kept. Comparing the same work and people arranged anew gives the right cause in all three.
- Field: queue mining (last wait seen beats queue formulas), flexible service systems, causes of waiting in logs, simulation with individual workers.
- Next: with leave, the 2012 loan log to build the method; the 2017 log of the same company is held back for a card.

## 2026-12-23 How the Santa Fe Institute studies complex systems (reading, no calculation)
- Correction by the author: the order was to study the institute's approach, not to research an organisation. R18 and the request for the loan logs are parked, not removed.
- Their way: one question across many kinds of system; a crude look at the whole first; every question put to four pillars (energy, dynamics, evolution, computation); parts make a pattern that changes the parts.
- Set against UET [AI]: strong on energy, weakest on evolution (where T018, T030, T036 failed), no effect of the whole back on its parts.
- "Order brings new conflict" now found in the field (Arthur 2021), with a condition: a market model settles if new ways are tried slowly, never if fast.
- Next: the author checks the proposed question, order made by parts and when it turns back on them, looked at in four unlike systems.

## 2026-12-23 R19: when order made by the parts settles, holds or never settles (sandbox, L0, no claim)
- One question to four unlike systems, as the author confirmed: rolls in water, power among monkeys, markets, city roads.
- Rule from known mathematics: order that helps itself slower than its support returns settles; faster, and using up more than it helps, never settles; helping more than it uses, it holds in a new state.
- Old news acts as self-help: the edge is h + g u d = k to first order; an order with a strong enough brake is not unsettled by news of any age.
- "Conflict, order, new conflict" holds in one of three cases, not always. Low-viscosity convection needs a third variable; the rule has no energy in it.
- Next: what moves the four numbers when the parts adapt; then data not yet seen.

## 2026-12-23 R20: calm lets the brake go; how order leads to new conflict (sandbox, L0, no claim)
- A brake costs effort all the time and its use is seen only through trouble, so calm wears it down (the author's "balance is not felt", result 9 of paper 1, made into a cause).
- If only seen trouble feeds the brake, average trouble is e/w whatever the outside does; a quieter outside makes it rarer and larger. Holds within 0.1 % in Bauch's 2005 vaccination model.
- A rule or custom that pulls harder than the brake is let go, q(B - m) > r e, holds the calm unseen; a weak one that also pulls a strong brake down can make the average worse, a floor does not.
- The mechanism is known in several fields. The law of averages fails for road deaths, where cars and laws hold the brake.
- Next: what holds the custom itself; then data not yet seen.

## 2026-12-23 R21: what holds the custom; the chain ends at a layer that holds itself (sandbox, L0, no claim)
- People keep a custom because others do, and putting breakers right costs effort only when there are breakers (Boyd et al. 2003, Santa Fe), so calm does not wear it down.
- It holds when the mutual pull beats the burden, s > e, and untaught newcomers are few, nu (1 - th) <= k (s - e)^2/(4 (s + a)); at the edge more than half still keep it.
- Chance loss takes a time that grows exponentially with group size; twice the newcomers undoes it.
- Three layers joined: one large outbreak lifts people over the divide, then calm without trouble being seen; with too many untaught newcomers the swings return.
- Cases read, chosen after the fact: 600 years of local custom that vanishes in fast-growing towns; a 25 % minority overturns, 21 % does not.
- Next: test on data not yet seen, the sharp point being collapse while a majority still keeps the custom.

## 2026-12-24 Note on R19-R21
- The author: thinking in systems alone drops the physics and what can be observed. R19-R21 hold rates and signs, not where energy goes or who receives what; they stay sketches (L0) and are not to enter the theory before they are joined to R22 (topic 0.26).

## 2026-12-24 R23: drifting together unseen; systems within systems joined to R22 (sandbox, L0, no claim)
- If all inside depends on differences only, a shift of the whole can be neither seen nor undone from inside: what cannot be returned to and what cannot be observed come from one symmetry.
- People who go by one another agree better and drift just as fast; what stops the drift is a mark outside, seen by some and passed on by the rest: offset v[1/(f c) + 1/(f K) - 1/K].
- Corrects R21: a custom holds itself only if it is keep-or-not; a custom of degree wanders, in a time that grows only in proportion to the group.
- Cases read, after the fact: the prototype kilogram, four centuries of drought records in China, Challenger, crowds of 200.
- Next: unseen data; the sharp point is that going by one another more strongly does not slow the drift.

## 2026-12-24 Note: people, norms and organisations parked by the author
- Far deeper than these models; the author's own book on it is unfinished and must be read first. R18-R21 and the part of R23 on people stay as they are and are not built on. Physics first: R24 in topic 0.26.
