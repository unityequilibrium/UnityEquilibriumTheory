# Why some things last, and what seeing them tells us

**Short version for a critical reader, 26 December 2026.** Author: Jirawat Chitkhanti

**What we ask of you: try to break this.** One counterexample or one wrong step is enough, and you need not read anything else first. The ideas and the six starting statements are the author's. The derivations, code and tests were done by an AI (Claude Opus 5.5 and 5.6). No physicist has read it yet. That is why we ask. The full paper, with sources and fifteen stated assumptions, is [here](https://github.com/unityequilibrium/UnityEquilibriumTheory/blob/7b458d071/core/PAPER1_FOUNDATION_DRAFT_EN.md).

## The question

A candle goes out when its wax is gone. A town can starve while the country has a surplus. A star seen tonight may no longer exist. Can one set of rules cover such cases, and what must be accepted first? We claim no new law of nature, and so far the rules give no result that differs from existing theory.

## Six premises

F is **usable energy**: free energy relative to the place where the system dumps its waste, counted from the least level that keeps its form. P is the **burn**: the temperature T of that place times the rate of entropy production.

| | Premise | Equation |
|---|---|---|
| A1 | Usable energy does not appear from nothing. S is intake from a source, l is loss to outside events, J is flow between systems. | dF/dt = S − P − l + ΣJ(in) − ΣJ(out) |
| A2 | We speak of systems that start to lose usable energy the moment the supply is cut, at a rate p. To keep their form they must burn at least that much. | P ≥ p > 0 |
| A3 | A system ends when it reaches the least level or is destroyed from outside. Its energy does not end. | F = 0, or a hit |
| A4 | A path between systems carries a limited flow. | 0 ≤ J ≤ K |
| A5 | News of another system is always old. | age a > 0 |
| A6 | Burning leaves a change outside, and we count systems seen by what their own burning gives off (a share ε of it). | entropy P/T per unit time; weight (εP)<sup>κ</sup>, κ > 0 |

A stone is outside A2: it is at rest and needs no burn. A flame, a whirlpool and a living cell are inside. The rate p can be measured: cut the supply and see how fast F of the form begins to fall.

## Ten results

F₀ is the usable energy at the start.

| | Result | In short |
|---|---|---|
| R1 | A group obeys the same balance as its members. | flows inside it cancel |
| R2 | What still stands at age t must have received net energy G from outside if t is longer than F₀/p. | G > p·t − F₀ |
| R3 | "Closed" holds only for a time: with intake up to g and an accepted error of a share d. | t ≤ d·F/g |
| R4 | Enough on average is not enough. The start must cover the largest running deficit, barring hits. | F₀ > largest deficit so far |
| R5 | A group A whose burn exceeds its intake plus the capacity K<sub>A</sub> of all paths into it loses a member, even while the whole gains energy. | within t<sub>A</sub> = F<sub>A</sub> / (P<sub>A</sub> − S<sub>A</sub> − K<sub>A</sub>) |
| R6 | An image of age a, showing energy F, settles that the system still stands only while a is short. The net loss since then is at most d₂ per unit time, with no hits. | a < F/d₂ |
| R7 | The entropy left behind counts how many times the initial energy was burnt, N. | Σ = N·F₀/T |
| R8 | Seen often, numerous and long-lived are different things. If P ∝ lifetime<sup>−m</sup> across kinds born equally often, what is seen leans to the short-lived when m > 1/κ. | seen ∝ lifetime<sup>1 − κm</sup> |
| R9 | A steady F hides how much flows through. Two systems hold 20; one takes in and gives out 4 a day, the other 1. Cut the intake and they last 5 and 20 days. | intake = outgo gives dF/dt = 0 |
| R10 | Waste heat of one system can feed a colder one. Users share room for entropy, not energy. Heat Q enters at T₀ and leaves at T<sub>c</sub>; user i burns B<sub>i</sub> and dumps at T<sub>i</sub>. | Σ B<sub>i</sub>/T<sub>i</sub> ≤ Q(1/T<sub>c</sub> − 1/T₀) |

## One case to do by hand

A **farm** has energy 100, takes in 10 and burns 3 a day. A **town** has 20, burns 4 and takes in nothing itself. One road brings it at most 2 a day. All dump heat at 300 K. An observer gets news 15 days late.

- Together they gain 10 − 3 − 4 = 3 a day, yet the town ends on day 20 ÷ (4 − 2) = **10**. By then the two hold 150, more than the 120 at the start.
- The town received 20 and burnt 40, so N = 2. The observer sees it until day **25**.
- A latecomer at 200 K that catches all the heat of the town can still use 40 × (1 − 200/300) = **13.3**. Check with R10, dropping 1/T₀ because the supply is not heat: 40/300 + 13.3/200 = 0.2 = 40/200, exactly at the limit.

All six premises hold in this case, so they do not contradict one another. Change it so that one premise fails and the other five hold, and some conclusion is lost. This can be done for each of the six.

## What data have said

Criteria were fixed before each run, but we had usually seen the data or a summary, so these are **not predictions**. Of 31 comparisons **14 passed, 10 did not decide and 7 failed**. White dwarfs, batteries and losses of sea cables feeding Great Britain are among those that passed. Animal lifespan, two tests of fasting and two of battery wear are among those that failed. Wherever the rules passed, the established theory passed too. No system has yet been found in which all six premises were measured together.

## Where to push

These are the places where we would look for an error first.

1. **A2 beyond its published proof.** Horowitz, Zhou and England (2017) proved P ≥ p for small systems in surroundings at one temperature. We extend it to bodies whose parts differ in temperature (flows, stars), arguing that support adds to the ways of losing energy and never stops them. *What would break it:* a support that closes no way of losing, yet holds the form for less than p. ([derivation](https://github.com/unityequilibrium/UnityEquilibriumTheory/blob/7b458d071/core/03_lanes/persistence/uet_least_burn.py))
2. **Are there really six?** Dropping A1, A2 or A3 loses the same conclusion. A4 and A5 both have a root in the speed of light. P ≥ p follows from the second law, on which A1 also rests, so only p > 0 is a choice. *What would break it:* deriving one premise from the other five.
3. **The limit in R10.** It assumes that each user's burn can be counted at the one temperature where that user dumps, and that nothing else makes negative entropy. *What would break it:* a chain of users that passes the limit with no other supply.
4. **R5 with stored energy.** The condition is Gale's theorem (1957) on steady flows; we add stores and the time t<sub>A</sub>. The values are taken as constant, and energy on its way counts as a member. *What would break it:* a group in deficit whose members all outlast t<sub>A</sub>.
5. **R8.** It needs equal birth rates, equal ε and one power law across kinds. For light in space κ = 3/2; m = 1 needs stores of equal size. *Is any real population close enough to this for the result to be of use?*
6. **The Sun as an example of R2.** Its own gravity could feed its light for some 10–30 million years by shrinking to its present size, and 450–1,400 million if it went on to a cold white dwarf. Its age is about 4,600 million. *Is usable energy well defined for a body held by its own gravity, as we use it?* ([estimate](https://github.com/unityequilibrium/UnityEquilibriumTheory/blob/7b458d071/core/03_lanes/persistence/uet_own_gravity.py))
7. **Sources.** We read several of them only in part or in abstract, and the paper marks which. *Have we used a theorem outside its conditions? Has someone already joined these pieces?*

If every step is right but you see no use for it, please tell us that too.

## How to answer

Reply to whoever sent you this. Give the label (A2, R5, …), what is wrong, and if you can the case that shows it. "I could not follow this sentence" is also useful. We will record every objection and what came of it. Your name will be mentioned only if you allow it.
