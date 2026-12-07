# Field map: black hole jets and the heating of cluster gas (2026-12-07)

Topic 0.2. The author's choice (chat, 2026-12-07): "Black hole jets", for the topic's question of the role of black holes in
organising the universe. Reading only: no code, no data, no card. How each source was read: [abstract] = abstract read
on 2026-12-07; [recall] = from memory, not reread. Wave BH2 (`core/03_lanes/persistence/uet_hole_engine.py`) already
covers the hole side (Blandford-Znajek store and load) and lists its own sources; they are not repeated here.

## 1. The problem the field set out to solve

Gas in the cores of clusters radiates X-rays fast enough to cool in less than 1 Gyr, so it should flow inward at
hundreds to thousands of M_sun/yr and form stars at that rate (the cooling-flow problem). Observed star formation is
10-100 times lower, and little gas is seen cooling below ~2 keV (McNamara et al. 2006, astro-ph/0604044, Abell 1835:
1000-2000 M_sun/yr predicted, 100-180 seen [abstract]). Something replaces the lost heat. The accepted answer is the jet
of the central black hole ("radio-mode" or "maintenance-mode" feedback).

## 2. Established models and what each fixed

| piece | model | published numbers | status |
|---|---|---|---|
| jet power from the hole | Blandford-Znajek; magnetically arrested disc (MAD) | efficiency ~30% at a = 0.5, ~140% at a = 0.99 (Tchekhovskoy, Narayan, McKinney 2011, 1108.0412 [abstract]); jets in MAD remove more angular momentum than is accreted and spin the hole down (Narayan et al. 2022, 2108.12380 [abstract]); spin-up/spin-down balance at a = 0.5-0.6 in a MAD (Curd & Narayan 2022, 2209.12081 [abstract]) | accepted in simulations |
| jet power measured | cavity enthalpy: P_cav = 4pV / t_age, 4pV for relativistic gas filling the bubble | cavities hold pV ~ 1e55 erg (galaxies) to 1e60 erg (rich clusters); radio luminosity is a poor gauge of P_cav, ratio a few to ~1000 (Birzan et al. 2004, astro-ph/0402348 [abstract]); 4pV [recall] | the field's standard gauge |
| heating balances cooling | P_cav vs L_cool across samples | AGN can balance cooling in over half of 33 central galaxies; holes grow at ~0.1 M_sun/yr on average (Rafferty et al. 2006, astro-ph/0605323 [abstract]); relaxed Planck-SZ clusters follow P_cav = L_cool, disturbed ones lie above (Olivares et al. 2023, 2306.09829 [abstract]); with shocks added, P_tot/L_cool is below a few tens for FR I and above ~100 for FR II (Ubertosi et al. 2023, 2212.10581 [abstract]) | accepted on average, large scatter |
| where the hole gets its fuel | hot (Bondi) accretion or cold chaotic accretion | P_jet tracks P_Bondi, ~2.2% of the rest mass at the Bondi radius goes into jets, 9 galaxies (Allen et al. 2006, astro-ph/0602549 [abstract]); confirmed for 14 of 20 galaxies with cool gas (Plsek et al. 2022, 2203.15809 [abstract]); Hydra A needs accretion far above Bondi, so cold gas feeds it (Wise et al. 2007, astro-ph/0612100 [abstract]); with mass loss on the way in, jet efficiency 100-300%, which needs MAD on fast-spinning holes (Nemmen & Tchekhovskoy 2015, 1406.7420 [abstract]) | disputed: hot vs cold feeding |
| how heat reaches the gas | shocks, sound waves, turbulence, mixing, cosmic rays | mixing beats turbulence by ~4x in jet simulations (Hillel & Soker 2016, 1504.04846 [abstract]); PdV work and mixing dominate, shocks and turbulence small (Bourne, Sijacki, Puchwein 2019, 1901.11030 [abstract]); turbulence only percent-level (Yang & Reynolds 2016, 1605.01725 [abstract]); cosmic-ray streaming heats when allowed to stream (Ruszkowski, Yang, Reynolds 2017, 1701.07441 [abstract]) | open: no agreed channel |
| how much the gas moves | Hitomi and XRISM line widths | Perseus 30-60 kpc: sigma = 164 +/- 10 km/s, turbulent pressure <= 4% (Hitomi 2016, 1607.04487 [abstract]); turbulence must be <~10% of the heating to match Hitomi (Mohapatra & Sharma 2019, 1810.00018 [abstract]); with XRISM, turbulent dissipation probably fails to balance cooling in Perseus and Virgo, Hydra A possibly (McNamara et al. 2026, 2604.19607 [abstract]) | turbulence as the main channel is disfavoured |
| why it self-regulates | precipitation / chaotic cold accretion | cold gas condenses when t_cool/t_ff < ~10, feeds the hole, the jet reheats until t_cool/t_ff > 10 (Sharma et al. 2012, 1106.4816; Gaspari, Ruszkowski, Sharma 2012, 1110.6063; Voit et al. 2017, 1607.02212 [abstracts]); observed floor 10 <~ t_cool/t_ff <~ 30, plausibly from magnetised thermal instability (Wibking, Voit, O'Shea 2025, 2506.10277 [abstract]); star formation starts below t_cool ~ 5e8 yr or K ~ 30 keV cm^2 (Rafferty, McNamara, Nulsen 2008, 0802.1864 [abstract]) | accepted as a framework; the number 10 is not derived |

## 3. What is still open (from the sources)

1. Which channel turns jet energy into heat (mixing, cosmic rays, sound waves, PdV); XRISM disfavours turbulence.
2. Whether the hole is fed by hot Bondi gas or by cold rain, and its spin (the "spin paradigm" of Nemmen et al. 2007,
   astro-ph/0612392 [abstract], needs a ~0.7-1).
3. Why the regulation sits at t_cool/t_ff ~ 10 rather than another number.
4. How long the cycle can run if the jet draws on spin (MAD jets spin the hole down; Narayan et al. 2022).

## 4. Data sets and their shape (digits not opened)

- Cavity samples: Birzan et al. 2004 (18 systems), Rafferty et al. 2006 (33 systems), Olivares et al. 2023 (Planck SZ,
  nearby clusters), Ubertosi et al. 2023 (15 systems with shocks): tables of P_cav and L_cool with errors.
- Jet vs Bondi power: Allen et al. 2006 (9 galaxies), Plsek et al. 2022 (20 galaxies), Nemmen & Tchekhovskoy 2015 (27).
- Gas motions: Hitomi Perseus (one region, one number), XRISM (a handful of clusters, 2026).
- Threshold: Rafferty et al. 2008 (46 central galaxies, central t_cool and entropy).

## 5. Where UET can connect (AI reading, not the author's)

- BH2 already has the store W = M - M_irr and a load that takes a fraction k of the rotational work. The jet is that load;
  the cavity is where its energy is written into the cluster gas. One equation set could run from the hole's store to the
  gas's heat, which is the gain on offer if the result only matches the field (a common ledger instead of separate
  jet, cavity and heating models). Gain not yet measured.
- The self-regulation loop (cooling feeds the hole, the hole heats the gas) is a feedback loop of the kind UET describes
  as energy flowing through a system; mapping it to UET's layer-3 terms would be an AI_GUESS until the author decides.
- Candidate first question (AI choice, for the author to accept or not): can the spin store alone pay for cluster
  heating over cosmic time, or must the jet be fed by accretion? It uses BH2's store and the measured cavity powers.
</content>
</invoke>
