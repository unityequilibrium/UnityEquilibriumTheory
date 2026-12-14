# Is D-He3 a better small, clean fuel than p-B11 against X-ray loss, and what does it cost in neutrons? (topic 0.32, 2026-12-14)

Question: the route map closed every p-B11 route. For the author's goal (small, clean fusion), does the field's
other nearly-clean fuel, D-He3, clear the X-ray wall, and what share of its energy leaves as neutrons?

## Physics in words
- D-He3 has charges 1 and 2 to bring together instead of 1 and 5. It fuses at lower temperature, with fewer
  electrons per reaction to radiate X-rays.
- Its products (an alpha and a proton, 18.35 MeV) are charged.
- But deuterons also fuse with each other. One D-D branch gives a 2.45 MeV neutron; the other gives tritium, which
  can burn with D and give a 14.1 MeV neutron. So D-He3 is nearly clean, not clean.

## Method
Script: `Code/03_Research/dhe3_vs_pb11_margin.py`.
- One temperature for ions and electrons [AI choice], to compare like with like.
- Reactivities: Bosch-Hale 1992 (Nucl. Fusion 32 611) fits, with coefficients from UWFDM-1268 Table 5 (read on the
  web, no download).
  - The script reproduces the report's check values to 3 digits, for example D-He3 at 100 keV gives 1.716e-16
    against 1.72e-16 cm^3/s.
  - The D-D fits end at 100 keV, so D-D is left out above 100 keV.
- X-rays: relativistic e-i + e-e (Xie 2024), the same formula as the p-B11 waves.
- Mix: He3 fraction 0.5 and 0.7 [AI choice]. Neutron share two ways: bred tritium burns fully (worst case), or it
  is removed before it burns.
- Q values [recall, standard].
- Not included: cyclotron loss, conduction, He3 supply.

## Numbers

| T (keV) | He3 fraction | fusion / X-ray power | neutron share, T burnt | neutron share, T removed |
|---|---|---|---|---|
| 50 | 0.5 | 2.60 | 7.3 % | 1.3 % |
| 70 | 0.5 | 3.89 | 5.8 % | 1.1 % |
| 100 | 0.5 | 4.55 | 5.6 % | 1.0 % |
| 100 | 0.7 | 2.63 | 2.5 % | 0.4 % |

p-B11 with the same formula and one temperature reaches at most 0.41 (148 keV). Making D-He3 D-rich raises the
ratio only by turning it into D-D/D-T fuel: at f = 0.1 and 50 keV the ratio is 4.4, but 35 % of the energy then
leaves as neutrons. For comparison, D-T sends 14.1 of its 17.6 MeV, 80 %, into the neutron [arithmetic].

## What it means
- D-He3 clears the X-ray wall by a factor of 2.6-4.6 at 50-100 keV, where p-B11 is 2.4-6 times below it. It is
  about 11 times better than p-B11 on this measure.
- The price is 1-6 % of the energy in neutrons, and 0.4-2.5 % with He3-rich fuel. That is 15-200 times fewer than
  D-T, but not zero. Whether that counts as "clean" is the author's choice.
- Clearing the X-ray wall is necessary, not sufficient. Size then enters through confinement (the Lawson triple
  product) and cyclotron loss, which are not computed here.
- He3 is scarce on Earth [recall]; supply is outside this wave.

## Status
Sandbox, no claim. Not UET-distinct; agrees with the field's ranking of D-He3 above p-B11 [recall].
