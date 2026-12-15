# Energy per kilogram of microplastic filtered from the open ocean (2026-12-15)

Question: at the measured microplastic load of the Great Pacific Garbage Patch, how much energy does each kilogram cost to filter out, compared with the energy the plastic contains, and at what concentration does filtering break even?

Script: `Code/03_Research/microplastic_filter_energy.py`. Sandbox, no claim. Not UET-distinct: the energy is pressure drop times volume, or drag times distance.

## Physics
- Energy per kg = dp / (eta c). It scales inversely with concentration.
- The capture fraction only multiplies it by a factor near 1. The legacy's typed 99 % against 50 % changes it by 1.98x.

## Inputs
- Patch: 1.6 million km^2. Microplastics (0.05-0.5 cm) about 2.5 kg/km^2 by Manta trawl (Lebreton et al. 2018), which is 8 % of the patch's plastic mass but 94 % of its pieces.
- Over a 0.5 m sampled depth (AI choice) this is 5.0 mg/m^3.
- In total that is 4000 t, the same order as 8 % of the paper's 79 kt [recall].

## Results
| Method | dp | Energy per kg | x plastic's energy | Break-even concentration |
|---|---|---|---|---|
| towed coarse net (half rho v^2, 0.75 m/s) | 0.29 kPa | 32 kWh | 2.9 | 0.014 g/m^3 (3x the patch) |
| pumped fine mesh | 10 kPa | 794 kWh | 71 | 0.36 g/m^3 (71x) |
| microfiltration membrane | 100 kPa | 7937 kWh | 714 | 3.6 g/m^3 (714x) |

- A single sweep of the patch with a 1 km barrier at 0.75 m/s takes 68 years. It costs about 128 GWh of towing for the 4000 t, and only particles above the mesh size are caught.
- The small particles that dominate the counts need the fine-mesh or membrane rows, which cost 70-700 times the plastic's own energy.
- The lever is upstream. Treated sewage, for example, removes 88-94 % of microplastics where the water is already being pumped and filtered. The 3-714x break-even factors say how much more concentrated the source must be than the patch.
- The AI guess written before the run (towed mesh several times the plastic's energy, fine filtration 100-1000x) matched.

## Legacy labels
The 99 % graphene-aerogel capture, the 70 % micro share and the "cycles" over a closed zone are LEGACY_UNREVIEWED. A real cleanup also faces the area (68 years per sweep) and the ocean's continued inflow, neither of which the legacy has.

## Checks
- At the break-even concentration the energy per kg equals the heating value exactly for every method.
- Mass from the swept volume equals areal load times area exactly.
- Drag times distance equals dp times swept volume. This is the same quantity written two ways, a bookkeeping check only.

## Values
- Pressure drops, efficiencies, sampled depth, barrier width and the 40 MJ/kg heating value are [recall] or AI choices.
