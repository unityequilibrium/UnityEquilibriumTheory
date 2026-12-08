# Field map (STANDARD §16.1): how open is the sky around an AGN outflow? (2026-12-05)

> Topic 0.2 · Claude, after the author chose "Map opening-angle data" following LK1 · reading only, nothing downloaded
> [passages] = passages read; [abstract] = abstract only; [recall] = AI memory, not opened

## 1. What LK1 needs

LK1's open fraction f = Omega/(4 pi) is the share of directions through which the **hot shocked-wind bubble** escapes
on the scale where the shell is pushed (pc to kpc). LK1 found: f >= 0.2 gives a threshold 0.8-1.9 M_sigma for every
start radius tried; f of a few % is start-dependent (0.07-0.99); f ~ 1e-3 gives 0.5. No survey measures this f
directly. Three observed angles are related to it, each with a different meaning.

## 2. Observed proxies

| Proxy | Scale | What it measures | Numbers | Read |
|---|---|---|---|---|
| NLR ionized bicones (HST [O III] kinematics) | 10 pc - 3 kpc | geometry of gas lit and pushed by the AGN; set mostly by the torus shadow | 17 Seyferts modelled out of 53; outer half-opening angle 25-62 deg; bicone axis not aligned with the host disc | Fischer et al. 2013, 1308.4129 [passages, Table 6] |
| Single-object bicone fits | 0.1-1 kpc | same, with quoted errors | NGC 3227: inner/outer 47 (+6/-2) and 68 (+1/-1) deg; NGC 5728: 50.2 deg; Mrk 573 true 53 vs apparent 34 deg | Falcone et al. 2024, 2405.20162; Durre & Mould 2018; Fischer et al. 2010 [abstract] |
| UFO detection rate (Fe K absorption) | 0.01-0.3 pc | covering fraction of the launched wind, not of the escape channels | >= 35% of radio-quiet AGN, covering C = 0.4-0.6; radio-loud (50 +- 20)%; ~30% in SUBWAYS QSOs; PDS 456 opening 71 deg, covering 0.7 | Tombesi et al. 2010, 2014; Matzeu et al. 2023; Luminari et al. 2018 [abstract] |
| Simulations | 10 pc - 10 kpc | where the hot bubble actually goes | winds escape along low-density polar channels after opening 10-500 pc cavities, then fill a wide solid angle (FIRE-3); UFO opening angle stops mattering after the first clouds; disc-like clouds give weaker feedback than spherical ones | Mercedes-Feliz et al. 2026, 2606.25025 [passages]; Wagner, Umemura & Bicknell 2013, 1211.5851 [passages]; Gabor & Bournaud 2014 [abstract] |

Conversion (geometry, not physics): a bicone of half-opening angle theta covers f = 1 - cos(theta) of the sky:
25 deg -> 0.09, 40 deg -> 0.23, 50 deg -> 0.36, 62 deg -> 0.53.

## 3. What the proxies mean for LK1's f (AI inference, not a result)

- Read naively, the NLR bicones give f ~ 0.1-0.5, the range where LK1's threshold is near M_sigma. This reading is
  not yet allowed as a test: the NLR cone is an ionization/radiation shadow in mostly low-Eddington Seyferts today,
  while LK1 needs the escape geometry of the hot bubble during the Eddington phase that sets M_sigma.
- UFO covering (0.4-0.7) is the launch geometry; Wagner et al. show it is forgotten after the first clouds, so it
  does not fix f.
- Simulations say the bubble escapes perpendicular to dense gas and then fills a wide angle; none quotes an escape
  solid angle in the form LK1 uses.
- **Disclosure:** these numbers have now been seen. A later card using them would be SEEN_SUMMARY, not blind.

## 4. Open questions

- No measured escape solid angle of hot bubbles in Eddington-phase hosts.
- Whether the bicone angle tracks the gas geometry (disc, torus) or only the radiation field.
- LK1 itself: at f of a few %, the threshold depends on where the shell starts (inside or outside the burned zone).

## 5. Usable data and shape (digits partly seen, see disclosure)

| Set | Form | Size | Errors |
|---|---|---|---|
| Fischer et al. 2013 Table 6 | table | 17 AGN (theta_min, theta_max, inclination, v_max, extent) | none quoted in the table |
| Single-object fits (NGC 3227, NGC 5728, Mrk 573, ...) | text/table | a handful | some quoted |
| UFO incidence (Tombesi 2010, Matzeu 2023) | statistics | 42 and 22 AGN | Poisson |

## 6. Big picture

LK1 turned the M-sigma question into a geometric one: the chain gives King's threshold if the hot bubble escapes
through >~ 20% of the sky. The field has angles of related things, not that number. A Test Card would need either a
mapping from bicone angle to escape fraction that the author accepts (now an AI_GUESS, so no card per §16.2 A3), or
a different observable. Gain over existing methods: none yet.
