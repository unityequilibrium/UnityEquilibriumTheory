# Why some things last, and what seeing them tells us: one set of rules for systems that must burn energy to persist

> **English draft 7 of the first paper (2026-12-26).** Author: Jirawat Chitkhanti. Written, derived and coded by Claude Opus 5.6 from six statements that the author confirmed on 2026-12-21. It follows [draft 8 in Thai](PAPER1_FOUNDATION_DRAFT_TH.md), which is the version the author checks. Where the two differ, the Thai draft holds. **Not submitted anywhere.**
>
> **Confirmed by the author**, in chat and from explanations in plain words, not from a reading of every line: the six premises and R1–R8 (2026-12-23); R10 (2026-12-24); the first explanation of why A2 must hold, and assumptions 5–15 of Section 6 (2026-12-25); the four conditions of A2, the Sun in R2, the microbes in R8, R9, Section 8 and the corrections of draft 4 (2026-12-26).
>
> **No physicist has read it yet.** A [short version for critical readers](PAPER1_FOR_READERS_EN.md) lists the places where we would look for an error first.
>
> **Changed from draft 6:** a note under A6 says that a trace needs an empty place to be written. The author has not yet read the wording.
>
> **Changed from draft 5:** item 13 of Section 6 now covers star clusters, which had been left open. The notes under A6 now say who burns when a thing is seen, and tell three layers of a trace apart. Section 7 names a work we had missed [41]. The author has not yet read these parts. R6 has a new paragraph on what light does not tell. A note under A2 says which things carry a before and after of their own. The premises and equations are unchanged; earlier changes are in the [update log](UPDATE_LOG.md). **[AI]** marks interpretations that the author may correct.

## Abstract

Everything decays, yet some things last, and we know the things that last only through images older than the present. We treat both facts with one set of rules. We start from six premises: an energy balance, a necessary burn, an end, limited paths, delayed news, and traces. Four come from established physics; the necessary burn and the end define which systems we speak of. We show (a) that the six can hold together, (b) that none follows from the other five and that dropping any of them loses a conclusion, and (c) that the main results follow by mathematics that can be checked by hand. Anything older than its initial energy allows must have been supplied from outside. A system with enough energy in total can still lose some of its parts. Whether a system is open or closed depends on the time span in question. Being seen often, being numerous and lasting long are three different things. A system in balance looks as if nothing were happening until the balance is lost. An end belongs to a system, not to the energy: what one system gives off is supply for those that come later, so the same energy can be used more than once, within a limit that can be worked out by hand. We state fifteen assumptions that the rules need and where they stop applying. We report the comparisons with data that failed along with those that passed. We claim no new law of nature, and the framework does not yet give a result that differs from existing theory.

## 1. The question

A candle goes out when its wax is gone. A town can run short of food while the country has a surplus. A star seen tonight may no longer exist. Each field has its own account of such cases. We ask whether they can share **one set of rules** and, if so, what must be accepted first.

We offer a list of premises that can be counted, the job each one does, and the limits beyond which the rules do not apply.

## 2. Premises

| Term | Meaning |
|---|---|
| **Usable energy F** | Energy that can still do work (free energy), relative to the place where the system itself dumps its waste. It is counted from the least level needed to keep the system's form, so F = 0 means that this level has been reached. "Usable" must therefore say for whom: the same energy can be useless to someone in warm surroundings and still usable to someone in colder ones (R10). |
| **Burn P** | The rate at which usable energy becomes unusable: the temperature of the place where waste is dumped times the rate of entropy production. T stands for that temperature throughout. |
| **F₀** | Usable energy at the start. |

| | Premise | As an equation | Origin |
|---|---|---|---|
| **A1 Balance** | Usable energy does not appear from nothing. | `dF/dt = S − P − l + inflow from other systems − outflow to other systems` | Energy conservation and the second law |
| **A2 Necessary burn** | The systems we speak of begin to lose usable energy as soon as the supply is cut. While such a system keeps its form it therefore burns at least as fast as that loss, p. | `P ≥ p > 0` | `p > 0` is the choice of the systems we speak of; `P ≥ p` follows from the second law [1, 2] |
| **A3 End** | A system ends when it reaches the least level or is destroyed from outside. **That system** ends; the energy does not. | `F = 0`, or a hit | Definition |
| **A4 Paths** | A path between systems carries a limited flow. | `0 ≤ J ≤ K` | Every real path has a limit |
| **A5 News** | What is known about another system is always old. | age of the news `a > 0` | Finite signal speed |
| **A6 Trace** | Burning leaves a change outside, and in the counts we speak of a system is seen by what its own burning gives off. | entropy `P/T` per unit time; weight in what is seen `(εP)^κ`, `κ > 0` | Second law, and a choice of how things are counted |

S is the energy a system takes from a source by itself. If the supply R arrives as heat, `S = (1 − Tc/Th)·c·R`, where Th is the source temperature, Tc the temperature at which waste is dumped, and c the uptake per unit of supply. The loss l is energy taken by outside events that do not destroy the system. ε is the share of the burn that is given off visibly, and κ says how strongly visibility grows with it.

**Two points need to be explicit.**

- **A2 chooses the kind of thing we speak of; the second law then says that it must burn.** Nothing stands still, but not everything must burn to keep its form. Everything has a rest state, the state it goes to if left alone, and so there are three kinds of things.
  - *Already at rest:* no burn is needed.
  - *Above rest, with the way down blocked:* no burn is needed until the barrier is crossed. The wax of an unlit candle is of this kind.
  - *Losing all the time:* a candle flame, a whirlpool and a living thing keep their form because energy flows through them and makes up for the loss.

  A2 is about the last kind. Motion does not decide the matter: a stone keeps its form without burning although it moves with the Earth all the time, and a planet stays in orbit because that is the path it follows without resisting. A time span must also be named (R3), because most barriers do not hold for ever. When the supply is cut and such a system ends, the energy does not end with it (R10). Things that need no burn are not left out of the account either, because they can be supply for other systems: a dead tree becomes coal that those who come later burn. The division into things that persist statically and things that must dissipate is due to Wong et al. [3]; Landauer [4] had drawn a similar line between kinds of memory device.
  - *Which things carry a before and after of their own* (added in draft 6; the author has not yet read the wording). Film a thing that stays the same and run the film backward. Whether anyone can tell depends on whether the thing burns: with a candle flame one can, with a thing at rest one cannot. To be right 99 times in 100 at least 4.5 kT must have been burnt, which is very little (Roldán and others, see Section 7). In surroundings at one temperature, the things that must burn to keep their form are therefore the only ones of the three kinds with a before and after of their own. The other two go forward in time just the same, but must borrow the order from something that burns in the same picture, or from a viewer who already knows how the film began, which is not free either (see under A6) ([code](03_lanes/persistence/uet_layer_cost.py)).
- **A6 has two halves.** The first, that burning leaves a change outside, already follows from the meaning of P and adds no assumption. The second is the independent part. It chooses a way of counting and is not a law about all seeing: the Moon and animals are seen by sunlight, and planets that give off no light have been found by their pull, which does not depend on brightness at all (Mróz et al. [5]). Counts that do not depend on burning (`κ = 0`) therefore exist, and they are cases where A6 fails (see R8).
  - *Who burns* (added in draft 6 after a question from the author, who has not yet read the wording). A thing that need not burn to keep its form, such as a stone, can still be seen, because something else burns. The light that bounces off the stone tells of the stone but uses energy from the Sun. For anything to be seen by light, usable energy must be spent somewhere, though not necessarily by the thing that is seen. In a closed box where everything is at one temperature nothing can be made out, although everything glows: what the stone gives off and what it bounces add up to just what the wall behind it sends. The evidence that something is there equals the usable energy of the light that arrives, divided by kT of the background. A stone as warm as its surroundings adds none of its own. If it bounces 30% of direct sunlight it sends on 23% of the usable energy, and the rest is burnt at the stone, which has no need of it ([code](03_lanes/persistence/uet_borrowed_light.py)). That a box at one temperature shows nothing has long been known (Kirchhoff, Gabor and Brillouin).
  - *A trace has three layers:* the whole trace, which every burn leaves; the part that can be read as information, which is never more than the whole (R7); and the part that someone actually sees. When a letter is burnt, smoke and heat do go out, but in practice nobody can read the message back from them.
  - *A trace needs an empty place to be written* (added in draft 7; the author has not yet read the wording). Footprints tell something because the waves have smoothed the beach first (Wolpert and Kipper [50]). To have an empty place, usable energy must stand behind it, so knowing how a film began is not free. To tell before from after by that knowledge, for a thing that does not burn, and be right 99 times in 100, at least 0.64 kT of usable energy must be there; for never being wrong it is kT ln 2, since "before or after" is a single yes/no question. This energy has to be there, but it is used up only if the thing forgets how it began or the trace is wiped. Nor does a trace say whether it belongs to the beginning or the end. If whatever wipes, writes and keeps the order is counted in the same picture, and all of it runs steadily, the floor of 4.5 kT under A2 returns ([code](03_lanes/persistence/uet_known_start.py)).

**The least burn p can be measured.** Cut the supply and see how fast the usable energy of the form begins to fall:

```
p = −(dF_form/dt)   just after the supply is cut
```

**Why it must burn at least this much.** None of the ways in which energy is lost, such as friction and leaking heat, ever gives usable energy back. What is added as support does not stop them, so it can only add to the burn. At the moment of the cut the form is still the same, so they go on consuming at the same rate. Horowitz, Zhou and England [1] and Horowitz and England [2] proved this for small systems in surroundings at one temperature, where the support may be at another. The same argument holds when the parts of the system have different temperatures, and so it covers flows and stars. This extension was written out by the AI and is tested ([code](03_lanes/persistence/uet_least_burn.py)). Real systems may burn more.

It holds under four conditions:

1. **The support does not close a way of losing.** Insulation lowers p itself.
2. **The loss begins at once.** Nothing blocks the way of a ball at rest on a hilltop, but while it rests it loses nothing, so p = 0 although it will fall. Such things are outside A2. So is a pendulum held upright by a vibrating base, which stored motion supports without a continuous burn; under repeated disturbance the stored energy runs out and it falls (Allahverdyan and Khalafyan [6]).
3. **The form is stated.** A hovering helicopter needs less and less power as its rotor is made wider, so "hovering" as such has no least burn. The stream of air driven by a given rotor has one.
4. **Waste is dumped at one temperature.** Between hot and cold surroundings even the rest state burns (Ge and Qian [7]), and that part must be separated first. How the balance is then kept is in Section 6, item 15.

If energy is spent once to make the form its own rest state, no further burn is needed.

## 3. Results

### R1. Parts and wholes obey the same rule
Add A1 over all members of a group A. Flows between members cancel, and only flows across the edge remain:

```
dF_A/dt = S_A − P_A − l_A + inflow across the edge − outflow across the edge
```

This has the form of A1. "A system inside a larger system" therefore needs no new rule at each level. For the flows to cancel exactly, energy on its way and the energy of attraction of each pair must be counted as members too (Section 6, items 8 and 13).

### R2. What outlasts its initial energy must have been supplied
Let G be the net energy received over an age t. By A1 what remains is `F₀ + G − burnt − lost`, and by A3 it must be positive. By A2 the energy burnt is at least p·t. So whatever still stands at age t has

```
G  >  p·t − F₀
```

Here p is its smallest value over the span in which the form counts as the same. If the system has stopped and started again, t is the time it has been running, not its age (Section 6, item 14).

- Without supply (G = 0) it lasts no longer than `F₀/p`.
- Seeing something older than `F₀/p` means that some **process** has supplied it up to then. It does not mean that the system managed itself well, and it does not say that the process will continue.
- If a system can lie dormant, p must be taken in that state and not while it is active. At the same temperature, microbes locked in ice burn about a million times less than when they grow, and no temperature was found at which they stop (Price and Sowers [8]). They can therefore last much longer without supply, but they do not escape A2.
- **A real case: the Sun.** Shrinking to its present size has given enough to feed its light for some 10–30 million years. Even counted down to the last state it could reach by itself, a cold white dwarf, its own gravity gives some 450 to 1,400 million years, depending on how much hydrogen is left inside ([code](03_lanes/persistence/uet_own_gravity.py)). It is about 4,600 million years old, so something has been feeding it. Kelvin reasoned in this way in 1862 and allowed for sources not yet known, but chose to believe that the Sun was young; the source was found later (Kragh [9]). This illustrates the reasoning and is not new evidence. The estimate is made relative to the Sun's own surface, so its light counts as no longer usable for the Sun, while it is still usable for the colder Earth (R10).

### R3. "Open" and "closed" need a time span
The author confirmed this meaning on 2026-12-22; the equation is by AI.

Assume that a system with more energy does not burn less. Compare a system that receives at most g per unit time with the same system fully closed. Their energies cannot separate faster than g, so they differ by at most g·t. If an error of a share d of F is accepted, then

```
the system may be treated as closed   while  t ≤ d·F/g ,   and must be treated as open beyond that.
```

The same system can thus be closed over a day and open over a million years without contradiction. With R2, no system of the kind we speak of can be fully closed for longer than F₀/p and still stand.

### R4. Enough on average is not enough
As long as it is not destroyed from outside, a system lasts to time t **if and only if** its initial energy exceeds the largest running deficit on the way (burnt and lost so far, minus received so far). "Average intake ≥ average burn + average loss" is therefore necessary for lasting indefinitely, but not sufficient. Stored energy carries a system across the gaps in supply. Only energy that can be drawn in time counts here (Section 6).

### R5. Enough in total, yet some parts run out
Apply R1 to any group A. Energy enters across its edge at no more than the total capacity K_A of the paths leading in (A4). If `P_A > S_A + K_A`, with these values constant, at least one member of A must run out within

```
t_A = F_A / (P_A − S_A − K_A)
```

however the flows are arranged, and even while the total energy of the whole system grows. Conversely, if no group is in this position and there are no hits from outside, some arrangement of flows supplies every member. The condition is Gale's theorem [10], which concerns steady flows without storage. We add the stored energy and the time left, t_A. This is what we mean by a *jam*. Living together helps when there is a surplus **and** the paths can deliver it.

### R6. What an old image says about the present
An image of age a shows a system with energy F. Suppose its net loss since then lies between d₁ and d₂ per unit time and there were no hits:

| Age of the news | Conclusion |
|---|---|
| `a < F/d₂` | It still stands. |
| `a > F/d₁` (with d₁ > 0) | It is gone. |
| in between | The image does not decide. |

If we do not know whether it is still being supplied, d₁ may be zero or negative, and no age of the news shows that it has ended. With hits at a rate h, the chance that it still stands is multiplied by e^(−ha).

**What the light does not tell** (added in draft 6, not yet read by the author; [code](03_lanes/persistence/uet_use_to_sight.py)). The table needs F, and light shows at best how fast energy is used. It shows neither how much was left nor how old the thing was. Take a group in which the stores and the burns each spread by a factor of about 2.7 between kinds, with steady births, no hits, and news as old as 0.3 of the mean life. The question "is it still there?" is then open by 0.92 bit. Knowing the kind of thing exactly (its first store and its burn) answers 0.51 of that, the burn alone 0.19, and a brightness uncertain by a factor of 2.7 only 0.09. Most is thus lost at the source and not on the way. A sharper telescope wins back only the last step; to know more one must measure the store that is left, or the age. If hits decide the end, nothing that could be known when the light left helps. The sizes belong to this example. In stars mass sets both store and burn, and colour tells something about age, so there light tells more.

### R7. The trace records how many times the initial energy was burnt
Count a life in rounds, `N = energy burnt over the life ÷ F₀`. At fixed temperature the energy burnt divided by T is the entropy produced (Esposito and Van den Broeck [11]), so the whole trace is

```
Σ = N·F₀/T
```

With no supply and no losses to outside events, a system that runs out has used one round. Every further round came from energy it received. The part of the trace that can be read as information is at most Σ.

### R8. Seen often, numerous, and long-lived are different things
Compare kinds of system that arise equally often. The number present is the birth rate times the lifetime. The number seen carries the extra weight `(εP)^κ` (A6). If burn falls with lifetime as `P ∝ lifetime^(−m)` across kinds, with equal ε, the number seen goes as `lifetime^(1 − κm)`. What is seen leans toward the short-lived if and only if `m > 1/κ`.

- For light in space κ = 3/2. Systems that spend a single store, of the same size in every kind, have m = 1, so what is seen leans toward the short-lived, in agreement with Kipping [12].
- For remains in proportion to the energy burnt κ = 1 (from R7). With m = 1 there is no lean either way.
- For comparison, a full count that does not depend on burning (κ = 0, A6 not satisfied) leans toward the long-lived, as the true numbers do.

**If things are seen in another way**, the weight is a different one. Things lit by the light of others are seen according to the area they turn to it, and things found by their pull according to their mass; their burn plays no part in either. What holds for every way of seeing is this: the seen shares equal the present shares in every case only if all kinds have the same weight, and if the weights are known the present shares can be recovered. The lean toward the short-lived belongs to things seen by their burning. Things seen by the light of others lean the opposite way, toward the long-lived, if bigger things last longer (added in draft 6).

Systems with a continuing supply differ. If burning does not wear them out, brightness says nothing about their lifetime.

**A real case: microbes in the sea.** Measured cell by cell, respiration differs more than a thousandfold between genera. Most of it comes from kinds that are few, and the most numerous kinds respire very little (Munson-McGee and others [13]). A count by respiration alone therefore gives a different picture from a count of cells. Lifetimes were not measured, and respiration is not the whole burn, since the numerous kinds may also use sunlight.

### R9. Balance hides what sustains it, until it is lost
The idea is the author's (2026-12-23): we do not notice what is in balance, as with breathing, and become aware of it only when something goes wrong. The equation is by AI.

By A1, F stays constant when what comes in equals what goes out:

```
intake = burn + loss + outflow    →    dF/dt = 0 ,   however large or small the two sides are.
```

An observer who watches only F sees no change and cannot tell how much energy passes through. If the intake is cut, F at once falls at the rate at which energy was going out. The hidden flow appears when the balance is lost.

For example, let two systems both hold a steady F = 20, one taking in and giving out 4 per day, the other 1 per day. They look the same. If the intake is cut and the outgoing rate stays as it was, the first has 5 days left and the second 20.

- "Steady" refers here only to the level of F. The author has written earlier that balance is not stillness but a flow that can go on, so this result covers only the simplest case of balance.
- Being steady does not mean that nothing is needed, nor does it say how much time is left once the balance is lost.
- The measurement of p in Section 2 uses the same principle: cut the supply and see how fast the energy falls.
- An outside observer has one more way to know, through what the burning gives off (A6), because burning goes on while F is steady.
- This is not the cancellation in R1. There, flows between members cancel when the group is seen as one. Here, what crosses the edge inward equals what crosses it outward. Both statements require that the edge be stated first.

### R10. The end of one is supply for the next
The idea is the author's (2026-12-24): energy only changes; when a mass has decayed away its energy still exists, and what comes later can make use of it. The equations are by AI.

A system that dumps its waste at temperature T₁ burns and gives off heat at T₁. To someone at the same temperature that heat is useless. Someone in colder surroundings at T₂ can still turn up to `1 − T₂/T₁` of it into work, the same factor as in S of Section 2. What is spent for the first is thus a supply S for the second.

Can this go on without end? It cannot. Let heat Q come in from a hot place at T₀, pass through any number of hands, and finally leave to the coldest place at T_c. The entropy produced in all is `Q/T_c − Q/T₀`. A user i that dumps at T_i and burns B_i altogether produces `B_i/T_i` of it (first half of A6), and whatever else produces entropy does not count negatively (second law). Hence

```
B₁/T₁ + B₂/T₂ + …   ≤   Q · (1/T_c − 1/T₀)
```

- **What the users share is room for entropy, not energy.** Together they can therefore burn more than Q.
- Example: one joule of heat from a place as hot as the surface of the Sun (5,772 K). A user at 255 K can burn at most 1 − 255/5772 = 0.956 J, and a user at 2.725 K who takes over the heat a further 1 − 2.725/255 = 0.989 J: **1.945 J from one joule.** No energy has been added; it has been used twice. If the joule arrives as sunlight, the first user gets less, 0.941 J, and the sum is 1.930 J, because light brings more entropy with it than heat does (Petela [14]). The limit above still holds; for light it could be made tighter.
- Handed down through very many users in small steps, the total stays below `Q · ln(T₀/T_c)`, since `1 − x ≤ −ln x`. From 5,772 K down to 2.725 K this is about 7.7 J per joule of heat, and less if it arrives as light.
- For a supply that is not heat, such as fuel, drop the term 1/T₀.
- The later user goes on being supplied after the first has ended, for as long as the energy is on its way, since energy, like news, takes time to arrive.

The limit is due to Hewitt, McKenzie and Weiss [15], who gave it for convection in planets and stars. This result uses more than the equation in A1: it uses what A1 rests on, that total energy is not lost and the second law. It adds no premise. It does not say how much the next user really catches, or whether there is a next user. Most light in space never meets anyone.

## 4. The six premises can hold together

To show that premises do not contradict one another it is enough to give one case where all of them hold. This case is made up so that it can be worked by hand. It is not a real system.

A **farm** has energy 100, takes in 10 and burns 3 per day. A **town** has 20, burns 4 and takes in nothing by itself; one road from the farm can carry 2 per day. A **hermit** has 20 and burns 4, like the town, but has no road and is therefore not counted with the farm and town. All dump heat at 300 K. An **observer** is far away, and news takes 15 days. A **latecomer** at 200 K takes up all the heat the town gives off.

| Question | By hand | Answer |
|---|---|---|
| Do the farm and town together have enough? | 10 − 3 − 4 = +3 per day | yes |
| How long does the hermit last? | 20 ÷ 4 | 5 days |
| How long does the town last? (R5) | 20 ÷ (4 − 2) | 10 days |
| How much do the farm and town hold when the town runs out? | 120 + 3 × 10 | 150, more than at the start |
| How much must the town receive to reach day 10? (R2) | 4 × 10 − 20 | 20, which is what the road carries, 2 × 10 |
| How many rounds does the town burn? (R7) | 40 ÷ 20 | 2: one of its own, one by road |
| The trace of the town (R7) | 40 ÷ 300 | 0.133 |
| Until when does the observer see the town? (R6) | 10 + 15 | day 25, although it ended on day 10 |
| How much more can the latecomer use of the heat from the town? (R10) | 40 × (1 − 200/300) | 13.3; with the town 53.3, from a supply of 40 |
| Is that within the limit? (R10) | 40/300 + 13.3/200 against 40/200 | 0.2 = 0.2, exactly at the limit |
| Lamps that burn 100 times more (R8, same total supply) | present 1/100; seen 100^1.5 ÷ 100 | 100 times fewer, yet seen 10 times more |

If the road could carry 4 or more, the town would not run out. The hermit, with no road, would still end on day 5.

## 5. No premise is idle

Drop one premise at a time while the other five still hold in the same case. Since this can be done for each of the six, none of them follows from the other five.

| Dropped | Change to the case | Conclusion lost |
|---|---|---|
| A1 Balance | Energy appears as needed | The hermit lasts forever with no supply; there is no jam |
| A2 Necessary burn | Nothing is lost when the supply is cut (p = 0), like a stone | the same |
| A3 End | A system goes on below its least level | the same |
| A4 Paths | The road carries any amount | Enough in total means enough for everyone with a road |
| A5 News | News arrives at once | What is seen is the present |
| A6 Trace (second half) | Everything is counted, whatever it burns | Seen often means numerous |

## 6. Assumptions that had gone unstated

While checking the argument for this paper we found fifteen assumptions that had to be said aloud.

1. **A least level of energy.** If a system burns less and less as its energy falls (`P = k·F`), the energy never runs out. "One round" holds only when energy is counted from the least level needed to keep the form. Counted from zero, the life is `ln(F₀/F_min)/k` and the system uses `1 − F_min/F₀` of a round.
2. **Averages are not enough** (R4). Criteria written with averages apply to large steady groups, not to every single system.
3. **Usable energies add only under conditions.** All parts must dump waste at the same temperature, and there is a further amount held in the correlation between two parts (T × mutual information) that belongs to neither.
4. **The whole universe has no larger system to supply it.** These rules speak of parts of the universe, not of the whole. Gravity can also build structure in a closed system, because a self-gravitating system gets hotter as it loses energy (Lynden-Bell [16]). Such structure needs no supply to arise. If it is hot and shines, however, it can keep its size only while something feeds it, as with the Sun (R2).
5. **A6 covers one way of counting** (`κ > 0`), in which systems are seen by what they give off themselves. Other ways exist and give other weights (R8).
6. **Whose end it is.** Earlier drafts said in A3 only that a system "is gone", which can be read as if its energy were gone too. The system ends; the energy is elsewhere (R10).
7. **The place where waste is dumped can change temperature** (A1). When the surroundings get colder, a thing warmer than they are gains usable energy with nothing coming in. One kilogram of water as warm as the day, 30 °C, can do no work; when the night air is at 20 °C it can do up to about 700 joules. Devices that live on this exist (Curry, Harris and White [17]). It must be counted as intake S, or A1 is wrong: `dF/dt` has the further term `−(entropy above that at the dump temperature) × dTc/dt`.
8. **Energy on its way must be counted** (A1 with A5). What has been sent and has not arrived is with nobody. The flows in R1 cancel exactly when the path is counted as one more member. A path that loses part of its load is a member that burns.
9. **F is what can be drawn in time** (A3). A system can end with energy left if the part that needs it is not supplied fast enough from the system's own reserve. This is the shortage of R5 inside a single system. The upper limits on life in R2 and R5 still hold, but statements that something still stands (R4, R6) need the F that can be drawn in time.
10. **p depends on the state** (A2). For things that can lie dormant the smallest p must be used (R2).
11. **The surroundings must not store energy and give it back** (A2). If part of them does, the energy of the part we look at can rise for a while although the supply is cut (Strasberg and Esposito [18]). That part must be counted in; the sum only falls.
12. **A single thing must not be too small** (A1 to A3). The warmth of the surroundings shakes everything with energies of size kT, where k is the Boltzmann constant. In a very small thing usable energy can therefore rise by itself now and then. The rules hold on average, but for a single thing luck must be allowed for. Let N be the number of rounds in R7.
    - *Life.* If the supply does not adjust to what is left, single lives spread around their mean by at least `√(2·N·kT/F₀)` of that mean (for long lives). With an energy of 10 kT the spread is at least 45%, with 20,000 kT 1%. More rounds on the same store make the end harder to tell, because luck adds up while the store does not grow.
    - *Packets.* Much energy is not enough; it must also be burnt in many small packets. A uranium-238 nucleus holds some 10⁸ kT but gives it off in one packet in its first step, so its time to decay is spread by a full 100%.
    - *Enough on average.* A system that receives a share m more than it burns may still end some day, with a chance of at least about `e^(−m·F₀/kT)`. If it receives exactly enough (m = 0) it ends for certain. Systems that adjust their burn or intake to what is left are outside this statement.
    - *Gain from nothing.* The chance that the energy ever stands x above its start with nothing coming in is at most `e^(−x/kT)`. A water drop of radius 1 µm rises by 1 µm on its own with a chance of about 5 in 100,000; at a radius of 10 µm this is about `e^(−9,900)`. For anything we can see with the eye the matter can be ignored.

    The first two points and the least chance in the third are proved for things without inertia that are driven steadily; a pendulum clock can do better (Pietzonka [19]). These are least uncertainties, and real things are usually far less certain for other reasons. If k small things can share their energy, the spread of their common life is smaller by `√k`, so a group can be certain where its members are not ([code](03_lanes/persistence/uet_small_systems.py)).
13. **For very large things the energy of gravity itself must be counted** (A1, A3 and R1).
    - *It always runs out.* The more such a thing shrinks the more it gives, which looks endless. It stops when the matter is stiff enough to hold itself up although cold, or when it becomes a black hole. All the energy that a thing of mass M can give off is at most Mc² (Hsu [20]), so F₀ is finite.
    - *Getting hotter does not mean having more.* A gas held by its own gravity heats up as it loses energy. In a simple model it heats during the first half of all it can give and cools during the second. Someone who watched only its temperature would think that it was gaining.
    - *The energy of a pair belongs to neither.* The flows in R1 cancel exactly when each pair is counted as one more member, like the path in item 8. The volcanoes of the moon Io use energy from the orbit of the pair Io and Jupiter (Lainey et al. [21]).
    - *When it can be left out.* A rock 1 km in radius holds about half a joule of it per kilogram. Only a body about as large as the Earth holds as much as the same mass of candle wax gives when burnt.
    - *Scope.* In Einstein's theory one cannot say where the energy of gravity is, only what the total is as seen from far away. F therefore applies to a whole thing with quiet surroundings, not to a piece of it and not to the whole universe. How far thermodynamics applies to such things is still disputed (Lorenzetti [22]).
    - *Star clusters* (added in draft 6, not yet read by the author; [code](03_lanes/persistence/uet_star_cluster.py)). A cluster has no walls and no surroundings at one temperature, so where is its waste dumped? Its stars trade energy as they pass one another, and energy leaks from the fast middle to the slow outer part. **The dump of the middle is therefore the outer part of the same cluster**, not the cold sky, and the premises are said of the middle. The whole cluster, if left alone, loses nothing and is not a system of the kind A2 speaks of.
      - *The least burn sets the supply.* Without supply the middle shrinks and heats, and collapses after about 16 relaxation times in our model (12 to 19 in the literature, Quinlan [25]). In nature it is fed before that point is passed, for example by close pairs of stars that tighten. In the model the energy it uses stays nearly the same, 6 to 8% of the cluster's binding energy per relaxation time, when the source is made ten thousand times weaker. The middle shrinks until the source gives enough. That the cluster and not the source decides is Hénon's insight (Hénon [23]; Gieles et al. [24]).
      - *Too much ends it as well.* What the middle uses stays in the cluster and pushes it apart. For things held by gravity the form has a highest level of energy as well as a least one. A3 as written covers the lower end. Coming apart from too much energy counts as being destroyed.
      - *Fed from where?* A pair of stars inside is supply for the middle, but a store the cluster has had all along if the whole is meant. "It has been fed" (R2) must therefore say whose edge is meant.
      - *Left out:* the pull of the galaxy, which draws stars off and ends real clusters sooner, stars of different mass, and gas lost by old stars.
14. **Whether an end can be undone** (A3 and R2). A3 says that a system ends when its energy runs out. It does not say that the end is final. What stops at once is the running; the form falls apart at its own rate. To start again something must come in from outside, and two things must hold:
    - *The form is still good enough.* In a simple model whose form wears at a constant rate k, the longest wait is `ln(S/p)/k`, where S is what it could take in with a whole form and ample supply. A form that hardly wears can wait very long. A thing that could take in only just what it burnt (S = p) has no time at all.
    - *The push is strong enough.* Many things need energy before they can take energy in; a fire must be hot before the wood burns. A push weaker than p never starts it, however long it lasts, unless something else saves it up first. The older the form, the stronger the push it needs.
    - *Real cases.* The Philae lander went dark on its comet for some 161 days and started again by itself when the sunlight was strong enough (Ulamec and others [26]). Old yeast spores need more sugar to wake, and below a certain ability no amount of sugar wakes them (Maire and others [27]). A brain without blood flow lasts only minutes, but longer when it is cold (McCullough and others [28]).
    - *The end is final* when the form itself has ended in the sense of A3. No new premise is needed, and the energy has not ended with it in any case (R10).
    - *A caution.* For things that can stop and start again, R2 must be used with the time they have been running, not with their age. Otherwise one would conclude that more came in than really did.

    Starting again is not going back. Even if the system is as it was, the energy used in between has been left outside. The model leaves out forms that are damaged by the restart itself, such as a heart when the blood flows back ([code](03_lanes/persistence/uet_restart.py)). That dead networks need both a repaired structure and a push is known (Sanhedrai and others [29]), and so is life that comes to a standstill and starts again (Clegg [30]).
15. **The thing needs no temperature, but the place where waste is dumped does** (A1, A2, A6 and R10). Wind, laser light and a gas so thin that its particles hardly collide have no temperature of their own. The premises still hold, because usable energy measures how far the energy in the thing is spread from its state of rest (Esposito and Van den Broeck [11]). The temperature that enters is that of the dump.
    - *Do not put in an average temperature.* It always gives too little usable energy. A wind of 10 m/s has 50 J of it per kilogram; the same energy held as warmth of still air has about 8,600 times less. The limit on lifetime in R2 then comes out too short, and one may wrongly conclude that the thing was fed.
    - *Surroundings with several temperatures.* Measure from the coldest part to which the thing can send heat, and count heat from the warmer parts as intake. The balance in A1 still closes.
    - *No dump at all.* Less can be got out. A thing equally hot throughout, on its own and unable to expand, holds much energy and can do no work with it; hot gas that can still push a piston is not bound by this (Allahverdyan and others [31]; for plasmas Helander and Mackenbach [32]). This is the extreme case of item 9.
    - *Light.* Direct sunlight can give at most about 93% of its energy as work. Scattered over the whole sky by a white cloud that absorbs nothing, it can give about 73%, although its energy is the same.
    - *R10.* For a user without a temperature, count the disorder it makes directly. The common limit does not change.

    Star clusters are in item 13. Quantum effects are left out ([code](03_lanes/persistence/uet_no_temperature.py)).

**A4 and A5 have a common root but are not the same premise.** Energy cannot travel faster than light, so every path has a limit: energy density × speed of light × area. But a slow path may be wide enough for everyone, and in the example of Section 4 a path without delay can still be too narrow. Real limits are usually far lower and must be measured ([code for items 5 and 7–11](03_lanes/persistence/uet_premise_limits.py)).

## 7. Earlier work

Every premise and most of the results have been stated before in their own fields.

| Subject | Source |
|---|---|
| Free energy balance of an open system: change = input − dissipation (A1) | Ge and Qian, eq. 5a [33] |
| Least burn needed to keep a form (A2) | Horowitz, Zhou and England [1]; Horowitz and England [2]; Avanzini et al., for chemical patterns [34] |
| Outlasting the energy at hand requires another source (R2) | Kelvin 1862, for the Sun (through Kragh [9]) |
| Holding a state with and without steady dissipation (A2) | Wong et al. [3]; Landauer, for memory devices [4] |
| Things that move on their own fuel and stop when it is gone | Liverpool et al. [35] |
| Structure sustained by energy flow; nested systems | Odum [36]; Chaisson [37]; Wong et al. [3] |
| Selection by survival without reproduction | Doolittle [38]; Lenton et al. [39] |
| Condition for supplying every group (R5) | Gale [10] |
| Stopping and starting again (Section 6, item 14) | Clegg, life that comes to a standstill [30]; Maire et al. [27]; Sanhedrai et al. [29] |
| Usable energy of things without a temperature (Section 6, item 15) | Esposito and Van den Broeck [11]; Allahverdyan et al. [31]; Helander and Mackenbach [32]; Petela, for light [14] |
| Separating levels by time scale (R3) | Simon and Ando [40] |
| Systems on a single store that are loud are seen first (R8) | Kipping [12] |
| Long life costs energy and is therefore rare, while the long-lived are found more easily (signs of technology) | Balbi and Grimaldi [41] |
| The same heat used again, and the limit on it (R10) | Hewitt, McKenzie and Weiss, for convection [15] |
| Least uncertainty of burn and of time in very small things (Section 6, item 12) | Barato and Seifert [42]; Gingrich et al. [43, 44]; Neri [45]; seen in experiment by Wang et al. [46]; Brittain, Jones and Ouldridge [47] ask how large a store a molecular machine needs against bad luck |
| Gravity: hotter as it loses energy, the limit on what can be given, cold stars held up by electrons (R2 and Section 6, item 13) | Lynden-Bell [16]; Hsu [20]; Chandrasekhar (textbook formulas) |
| Traces and information (R7) | Esposito and Van den Broeck [11]; Rovelli [48] |
| How much must be burnt to tell before from after (A2) | Roldán et al. [49] |
| A trace needs an empty place, and how much energy must stand behind it (A6) | Wolpert and Kipper [50]; Feng and Crooks [51]; Sagawa and Ueda [52] |

The idea of structures that exist because energy flows through them is usually credited to Prigogine. We could not open his original texts, so we give the credit without attributing any particular statement to him.

Our own part is to place all of this on one countable set of premises, to show that the set is consistent and has no idle member, and to connect two lines of work that do not cite each other in the parts we read: selection by survival [39] and the bias of detection [12]. Balbi and Grimaldi [41] already weigh the energy cost of a long life against the bias of detection, for signs of technology; in the part we read they use neither a balance of energy nor a brightness that comes from burning. In one day of searching we did not find the case of continuing supply in R8 stated elsewhere. That says only that we have not found it.

## 8. Comparison with data

Pass and fail criteria were fixed before every run. In most cases, however, we had already seen the data or a summary of them, so these comparisons are **not predictions**. Wherever the rules passed, the established theory of the field passed as well.

| Part of the rules | Passed | Not decisive | Failed |
|---|---|---|---|
| Energy, burn and lifetime (A1–A3) | T007 algae; T008 and T043 white dwarfs; T009 radioactive decay; T017 yeast; T057 and T058 batteries | T002 and T014 star fractions; T023 and T025 bats and birds; T033 power plants; T034 and T035 fasting | **T018** animal lifespan from equal energy per gram in all species; **T030 and T036** fasting; **T059 and T060** wear and stuck capacity in LiFePO4 batteries |
| Paths (A4) | T064 27 losses of sea cables that feed Great Britain | T062 South Australia cut off from its grid | **T063** a first set of 48 cable losses |
| News and seeing (A5) | T010–T013 and T022 speed and age of signals | — | — |
| Trace (A6) | T006 mass lost by the Sun | T026 and T028 yeast and genomes | **T027** sugar left behind by yeast |

- **What the failures suggest.** T018, T030 and T036 concern living bodies, which can adjust their burn and repair themselves, while those tests took the burn as a fixed law. [AI] This is a guess at the cause and has not been tested. T059 and T060 failed on added assumptions about wear and levelling that are not among the six premises.
- **R10 has not been compared.** We looked for real data that could decide and found none. In hurricanes, which reuse the heat of their own friction, the measurements scatter more than the difference to be seen. Desalination plants with many stages do reuse heat, but they are built to do so, which is no test ([details, in Thai](../topics/0.26_Cosmic_Dynamic_Frame/Doc/R27_USED_AGAIN_FIELD_AND_DATA_2026-12-24.md)).
- **What the comparison of limited paths (A4) gives.** Europe has enough electric power, but Great Britain receives only what the sea cables carry. When a cable is lost, R5 says that the island begins to run down at the rate of the deficit divided by the stored energy, which in the first second is the rotation of the generators. This is the swing equation that power engineers already use, and they have compared it with such losses [53].
  - *T064 passed.* In 27 losses the grid frequency fell at the moment the cable was lost, and its rate followed this ratio better than three rivals. The fall was only 0.74 of the rate in the equation. We had seen a similar value in T063 and had lowered the bottom of the accepted range before the run, so the comparison speaks for the proportion and does not confirm the size.
  - *Weak point.* That the stored energy matters is firm. That the size of the deficit matters rests on three losses of one small cable; without them the result would not have been decisive.
  - *T063 failed.* Six of its 48 records were read one hour off by the AI, and two more were probably no sudden losses. That set was not run again. With the hour put right the result would have been not decisive, not a pass.
  - *Not tested:* the time to the end, `t_A`, because the island never ran out in these events.
- **What is missing.** The six premises have never been compared together in a single system. A search found no system in which all six were measured. One single thing cannot supply them all, because the second half of A6 is about counting many things; it takes a group whose members are measured one by one, and among studies of single cells we found none with all six either ([search record, in Thai](03_lanes/persistence/SEARCH_ONE_SYSTEM_ALL_SIX_2026-12-25.md)).
- **Other comparisons** in the project (gravity, dark energy, black holes, quantum matter, the atmosphere and technology) do not test these six premises directly and are not counted as evidence here. The full list, failures included, is in the [README](../README.md) and the [result records](../docs/standard/results/).

## 9. Limits, and what would show this to be wrong

**Not given in this paper:** the values of S, P, l, K, c and T, which must be measured for each system; why time has one direction (we take it that what is done today affects tomorrow and not yesterday, and the second law used in A1 and A2 already has a direction in it; we can only say how much must be burnt to tell before from after, see under A2); adaptation; and systems without a clear edge.

**In the wider theory but left out here:** four ways in which jams arise by themselves, stuck energy, wear per round, paths that adjust themselves, the effect of news on living together, how much of the arriving energy a thing without life can catch, and the links to gravity: horizons, the energy law as it comes out of Einstein's equation, the place that a body holds, and places that can still be seen but no longer returned to. All of these need assumptions beyond the six ([extensions](UET_THEORY_EXTENSIONS_TH.md) and [UET_THEORY](UET_THEORY.md), both in Thai). Among them, paths that adjust themselves have been compared with data once and **failed** (T061, gizzards of red knots).

**No better method for ranking lifetimes** (added in draft 6, not yet read by the author). We held a contest in simulated worlds where the answer is known: which of two kinds of thing lasts longer, judged from their light and an incomplete list of facts. The rules were fixed before the single run. Our premises put together **lost** to an expert who uses known methods, 0.31 against 0.47 (right answers less wrong ones). They were wrong less often, 0.1% against 1.5% of the answers, but were silent far more often, and when made to answer equally often they did no better than counting numbers over births. What this paper offers is one consistent account and a way to see what a sighting cannot tell, not a better estimator ([code](03_lanes/persistence/uet_contest.py), [result](07_artifacts/persistence/ct1_contest.json)).

**The rules would be wrong if:**

- a system whose p has been measured (cut the supply and see how fast the energy of its form falls) went on running for longer than `F₀/p` with nothing coming in. Then A1 or A2 is wrong.
  A1 rests on energy conservation and the second law, so an unseen supply or an error of measurement must be looked for first. This part is hard to refute. What is more at risk is R5, R8 and the question of how useful these rules are for real systems.
  A very small system can outlast `F₀/p` by luck, so there the mean over many must be used (Section 6, item 12).
- stored energy, paths and burn were all measured, and every member of a group in deficit still stood after `t_A`. Then R5 does not apply to that system.
- in a population seen by its own light, with birth rates known and brightness corrected for, the numbers did not follow the lifetimes. Then R8 is wrong.
- a group were found whose sum of (energy burnt ÷ temperature at which each dumps its waste) exceeds the limit in R10 with no other supply. Then R10 is wrong. Like A1, it rests on the second law and is hard to refute.

## 10. How to check this without trusting us or an AI

An AI (Claude Opus 5.5 and 5.6) wrote the derivations, the code and the tests, so passing tests are not a reason to believe the result. There are three ways to check it that do not depend on an AI.

1. **By hand.** The results in Section 3 use only the four operations of arithmetic and inequalities. Every line of the table in Section 4 can be done with a calculator.
2. **By counterexample.** Find a system for which A1–A6 hold and one of the results does not. One is enough.
3. **With your own code.** Write A1 again from scratch, reproduce the numbers in Section 4, and only then compare with ours ([code](03_lanes/persistence/uet_foundation.py), [tests](05_tests/physics/test_foundation.py); for R10: [code](03_lanes/persistence/uet_passed_on.py), [tests](05_tests/physics/test_passed_on.py); for A2: [code](03_lanes/persistence/uet_least_burn.py), [tests](05_tests/physics/test_least_burn.py); for Section 6: [code](03_lanes/persistence/uet_premise_limits.py), [tests](05_tests/physics/test_premise_limits.py); for very small things: [code](03_lanes/persistence/uet_small_systems.py), [tests](05_tests/physics/test_small_systems.py); for gravity: [code](03_lanes/persistence/uet_own_gravity.py), [tests](05_tests/physics/test_own_gravity.py); for star clusters: [code](03_lanes/persistence/uet_star_cluster.py), [tests](05_tests/physics/test_star_cluster.py); for what light tells: [code](03_lanes/persistence/uet_use_to_sight.py), [tests](05_tests/physics/test_use_to_sight.py), and [code](03_lanes/persistence/uet_borrowed_light.py), [tests](05_tests/physics/test_borrowed_light.py); for starting again: [code](03_lanes/persistence/uet_restart.py), [tests](05_tests/physics/test_restart.py); for things without a temperature: [code](03_lanes/persistence/uet_no_temperature.py), [tests](05_tests/physics/test_no_temperature.py)).

**Who did what.** The six statements, the ideas of R9 and R10 and the meanings of the terms are the author's. Arranging them as premises, the derivations, the code and the search of earlier work were done by the AI; the author chose among and corrected the meanings.

## References

How far we read each source is stated, so that a reader can judge how much weight each citation bears.
**F** = read in full or nearly so; **P** = only the parts cited; **A** = abstract only; **S** = original not read, known through the source named.

1. J. M. Horowitz, K. Zhou, J. L. England, Minimum energetic cost to maintain a target nonequilibrium state, *Phys. Rev. E* 95, 042102 (2017). [arXiv:1703.04722](https://arxiv.org/abs/1703.04722). P
2. J. M. Horowitz, J. L. England, Information-theoretic bound on the entropy production to maintain a classical nonequilibrium distribution using ancillary control (2017). [arXiv:1707.00367](https://arxiv.org/abs/1707.00367). P
3. M. L. Wong, C. E. Cleland, D. Arend, S. Bartlett, H. J. Cleaves, H. Demarest, A. Prabhu, J. I. Lunine, R. M. Hazen, On the roles of function and selection in evolving systems, *PNAS* 120, e2310223120 (2023). [doi](https://doi.org/10.1073/pnas.2310223120). F
4. R. Landauer, Irreversibility and heat generation in the computing process, *IBM J. Res. Dev.* 5, 183–191 (1961). [doi](https://doi.org/10.1147/rd.53.0183). P (four of nine pages)
5. P. Mróz et al., No large population of unbound or wide-orbit Jupiter-mass planets, *Nature* (2017). [doi](https://doi.org/10.1038/nature23276). A
6. A. E. Allahverdyan, E. A. Khalafyan, Energy cost of dynamical stabilization: stored versus dissipated energy, *Entropy* 24, 1020 (2022). [doi](https://doi.org/10.3390/e24081020). P
7. H. Ge, H. Qian, The physical origins of entropy production, free energy dissipation and their mathematical representations, *Phys. Rev. E* 81, 051133 (2010). [arXiv:0911.3984](https://arxiv.org/abs/0911.3984). A
8. P. B. Price, T. Sowers, Temperature dependence of metabolic rates for microbial growth, maintenance, and survival, *PNAS* (2004). [doi](https://doi.org/10.1073/pnas.0400522101). P (abstract and the part on methods)
9. H. Kragh, The source of solar energy, ca. 1840–1910: from meteoric hypothesis to radioactive speculations (2016). [arXiv:1609.02834](https://arxiv.org/abs/1609.02834). P; W. Thomson (Kelvin), On the age of the Sun's heat (1862), is known through it.
10. D. Gale, A theorem on flows in networks, *Pacific J. Math.* 7, 1073–1082 (1957). [doi](https://doi.org/10.2140/pjm.1957.7.1073). F
11. M. Esposito, C. Van den Broeck, Second law and Landauer principle far from equilibrium, *EPL* 95, 40004 (2011). [arXiv:1104.5165](https://arxiv.org/abs/1104.5165). P
12. D. Kipping, The Eschatian hypothesis (2025). [arXiv:2512.09970](https://arxiv.org/abs/2512.09970). F
13. J. H. Munson-McGee et al., Decoupling of respiration rates and abundance in marine prokaryoplankton, *Nature* (2022). [doi](https://doi.org/10.1038/s41586-022-05505-3). P
14. R. Petela, Exergy of heat radiation, *J. Heat Transfer* 86, 187–192 (1964). S; the formula is standard and was worked out again with our own [code](03_lanes/persistence/uet_no_temperature.py).
15. J. M. Hewitt, D. P. McKenzie, N. O. Weiss, Dissipative heating in convective flows, *J. Fluid Mech.* 68, 721–738 (1975). S; its equations are quoted in L. K. Currie, M. K. Browning, The magnitude of viscous dissipation in strongly stratified two-dimensional convection (2017), [arXiv:1707.08858](https://arxiv.org/abs/1707.08858).
16. D. Lynden-Bell, Negative specific heat in astronomy, physics and chemistry, *Physica A* 263, 293–304 (1999). [arXiv:cond-mat/9812172](https://arxiv.org/abs/cond-mat/9812172). P
17. J. Curry, N. Harris, N. White, Thermal energy harvesting from slow variations in environmental temperatures, *Micromachines* 14, 1202 (2023). [doi](https://doi.org/10.3390/mi14061202). A
18. P. Strasberg, M. Esposito, Non-Markovianity and negative entropy production rates, *Phys. Rev. E* 99, 012120 (2019). [doi](https://doi.org/10.1103/PhysRevE.99.012120). A
19. P. Pietzonka, Classical pendulum clocks break the thermodynamic uncertainty relation, *Phys. Rev. Lett.* 128, 130606 (2022). [arXiv:2110.02213](https://arxiv.org/abs/2110.02213). P
20. S. D. H. Hsu, Zero energy configurations in general relativity (1998). [arXiv:gr-qc/9801106](https://arxiv.org/abs/gr-qc/9801106). P
21. V. Lainey, J.-E. Arlot, Ö. Karatekin, T. Van Hoolst, Strong tidal dissipation in Io and Jupiter from astrometric observations, *Nature* (2009). [doi](https://doi.org/10.1038/nature08108). A
22. L. Lorenzetti, Making sense of gravitational thermodynamics (2024). [arXiv:2402.12410](https://arxiv.org/abs/2402.12410). P
23. M. Hénon, in A. Hayli (ed.), *Dynamics of Stellar Systems*, IAU Symp. 69, Reidel, p. 133 (1975). S; known through [24].
24. M. Gieles, D. C. Heggie, H. Zhao, The life cycle of star clusters in a tidal field, *MNRAS* 413, 2509 (2011). [arXiv:1101.1821](https://arxiv.org/abs/1101.1821). P
25. G. D. Quinlan, The time-scale for core collapse in spherical star clusters, *New Astronomy* (1996). [arXiv:astro-ph/9606182](https://arxiv.org/abs/astro-ph/9606182). A
26. S. Ulamec et al., Rosetta Lander – Landing and operations on comet 67P/Churyumov–Gerasimenko, *Acta Astronaut.* (2016). [DLR copy](https://elib.dlr.de/105276/). P (energy, radio and waking)
27. T. Maire, T. Allertz, M. A. Betjes, H. Youk, Dormancy-to-death transition in yeast spores occurs due to gradual loss of gene-expressing ability, *Mol. Syst. Biol.* (2020). [doi](https://doi.org/10.15252/msb.20199245). P
28. J. N. McCullough et al., Cerebral metabolic suppression during hypothermic circulatory arrest in humans, *Ann. Thorac. Surg.* 67, 1895–1899 (1999). [doi](https://doi.org/10.1016/s0003-4975(99)00441-5). A
29. H. Sanhedrai et al., Reviving a failed network through microscopic interventions (2022). [arXiv:2011.14919](https://arxiv.org/abs/2011.14919). P
30. J. S. Clegg, Cryptobiosis: a peculiar state of biological organization, *Comp. Biochem. Physiol. B* 128, 613–624 (2001). [doi](https://doi.org/10.1016/s1096-4959(01)00300-1). A
31. A. E. Allahverdyan, R. Balian, T. M. Nieuwenhuizen, Maximal work extraction from quantum systems (2004). [arXiv:cond-mat/0401574](https://arxiv.org/abs/cond-mat/0401574). A
32. P. Helander, R. J. J. Mackenbach, Available energy of plasmas with small fluctuations (2024). [arXiv:2405.12599](https://arxiv.org/abs/2405.12599). A
33. H. Ge, H. Qian, Dissipation, generalized free energy, and a self-consistent nonequilibrium thermodynamics of chemically driven open subsystems, *Phys. Rev. E* 87, 062125 (2013). [arXiv:1106.2564](https://arxiv.org/abs/1106.2564). P
34. F. Avanzini, T. Aslyamov, É. Fodor, M. Esposito, Nonequilibrium thermodynamics of non-ideal reaction-diffusion systems: implications for active self-organization (2024). [doi](https://doi.org/10.1063/5.0231520). A
35. T. B. Liverpool, K. K. Müller-Nedebock, X. Chao, C. Yuan, The physics and mathematics of living and dying matter (2025). [arXiv:2507.14294](https://arxiv.org/abs/2507.14294). P
36. H. T. Odum, Energy circuit language and energy transformation in asymptotic growth, in W. Gray, N. D. Rizzo (eds.), *Unity Through Diversity: A Festschrift for Ludwig von Bertalanffy*, Gordon and Breach, New York, pp. 361–375 (1973). [scan](https://www.emergysociety.com/wp-content/uploads/OdumHT.1973.Energy-Circuit-Language-and-Energy-Transformation-in-Asymptotic-Growth.pdf). F
37. E. J. Chaisson, The natural science underlying big history, *Sci. World J.* 2014, 384912 (2014). [arXiv:1406.2730](https://arxiv.org/abs/1406.2730). P
38. W. F. Doolittle, Natural selection through survival alone, and the possibility of Gaia, *Biol. Philos.* 29, 415–423 (2014). [doi](https://doi.org/10.1007/s10539-013-9384-0). A
39. T. M. Lenton, T. A. Kohler, P. A. Marquet, R. A. Boyle, M. Crucifix, D. M. Wilkinson, M. Scheffer, Survival of the systems, *Trends Ecol. Evol.* 36, 333–344 (2021). [doi](https://doi.org/10.1016/j.tree.2020.12.003). P
40. H. A. Simon, A. Ando, Aggregation of variables in dynamic systems, *Econometrica* 29, 111 (1961). [doi](https://doi.org/10.2307/1909285). A; the theorem was read through M. Shpak, P. Stadler, G. Wagner, L. Altenberg, Simon-Ando decomposability and fitness landscapes (2004), [arXiv:q-bio/0403030](https://arxiv.org/abs/q-bio/0403030).
41. A. Balbi, C. Grimaldi, Technosignatures longevity and Lindy's law, *Astron. J.* 167 (2024). [arXiv:2405.00020](https://arxiv.org/abs/2405.00020). P (introduction and the first part of the model)
42. A. C. Barato, U. Seifert, Thermodynamic uncertainty relation for biomolecular processes, *Phys. Rev. Lett.* (2015). [arXiv:1502.05944](https://arxiv.org/abs/1502.05944). A
43. T. R. Gingrich, J. M. Horowitz, N. Perunov, J. L. England, Dissipation bounds all steady-state current fluctuations, *Phys. Rev. Lett.* (2016). [arXiv:1512.02212](https://arxiv.org/abs/1512.02212). P
44. T. R. Gingrich, J. M. Horowitz, Fundamental bounds on first passage time fluctuations for currents, *Phys. Rev. Lett.* 119, 170601 (2017). [doi](https://doi.org/10.1103/PhysRevLett.119.170601). A; a form for any starting state is in A. Pal, S. Reuveni, S. Rahav (2021), [arXiv:2103.16578](https://arxiv.org/abs/2103.16578). P
45. I. Neri, Universal tradeoff relation between speed, uncertainty, and dissipation in nonequilibrium stationary states, *SciPost Phys.* 12, 139 (2022). [arXiv:2103.15007](https://arxiv.org/abs/2103.15007). P
46. G. M. Wang, E. M. Sevick, E. Mittag, D. J. Searles, D. J. Evans, Experimental demonstration of violations of the second law of thermodynamics for small systems and short time scales, *Phys. Rev. Lett.* 89, 050601 (2002). [doi](https://doi.org/10.1103/PhysRevLett.89.050601). A
47. R. A. Brittain, N. S. Jones, T. E. Ouldridge, Biochemical Szilard engines for memory-limited inference (2018). [arXiv:1812.08401](https://arxiv.org/abs/1812.08401). P
48. C. Rovelli, Memory and entropy, *Entropy* 24, 1022 (2022). [doi](https://doi.org/10.3390/e24081022). P
49. É. Roldán, I. Neri, M. Dörpinghaus, H. Meyr, F. Jülicher, Decision making in the arrow of time, *Phys. Rev. Lett.* 115, 250602 (2015). [arXiv:1508.02018](https://arxiv.org/abs/1508.02018). P
50. D. H. Wolpert, J. Kipper, Memory systems, the epistemic arrow of time, and the second law, *Entropy* 26, 170 (2024). [doi](https://doi.org/10.3390/e26020170). P
51. E. H. Feng, G. E. Crooks, Length of time's arrow, *Phys. Rev. Lett.* 101, 090602 (2008). [arXiv:0809.0025](https://arxiv.org/abs/0809.0025). P
52. T. Sagawa, M. Ueda, Minimal energy cost for thermodynamic information processing: measurement and information erasure, *Phys. Rev. Lett.* 102, 250602 (2009). [arXiv:0809.4098](https://arxiv.org/abs/0809.4098). P (through a summarising tool)
53. P. S. Wright, P. N. Davis, C. Grant, S. Lodetti, D. Ritzmann, A proposed reference method to verify electrical power system inertia measurements (2024), preprint, not peer reviewed. [doi](https://doi.org/10.36227/techrxiv.173202802.22056769). P, with its numbers masked.
