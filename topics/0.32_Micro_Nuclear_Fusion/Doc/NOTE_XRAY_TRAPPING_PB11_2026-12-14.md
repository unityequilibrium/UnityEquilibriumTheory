# Can a p-B11 plasma trap its own X-rays, and what does trapping cost? (topic 0.32, 2026-12-14)

Question: if the plasma is thick enough to re-absorb its own X-rays, can p-B11 burn, and how much energy does the
burning sphere need?

## Physics in words
The previous wave found the best fusion/X-ray ratio 0.84, at any size, because every X-ray escaped.
- In a thick plasma an X-ray is re-absorbed by an electron before it reaches the edge. The inside fills with a
  radiation field close to a blackbody at the plasma temperature.
- The net loss is then only what leaves the surface. Surface grows as R^2 and fusion as R^3, so above some radius
  fusion wins. Size enters for the first time.
- The price: a blackbody at 100-300 keV holds a very large energy density a T^4. The driver must fill that field
  as well as heat the fuel.

## Method
Script: `Code/03_Research/xray_trapping_pb11.py` (reuses the two previous scripts).
- One temperature, T_e = T_i [AI choice: a thick plasma no longer drains its electrons through escaping X-rays].
- Kirchhoff in local thermal equilibrium: kappa_P = P_brems / (c a T^4), so the optical-depth-one radius is
  R_thick = c a T^4 / P_brems. P_brems is the relativistic e-i + e-e value of Xie 2024.
- Burn: fusion in the sphere >= blackbody flux through its surface, so R_burn = 3 sigma T^4 / P_fus.
  With sigma = c a / 4 this gives the identity R_burn / R_thick = (3/4) P_brems / P_fus.
- Heating energy of the burning sphere: (a T^4 + thermal energy of the fuel) x volume.
- Both radii scale as 1/n_e^2.
- Not included: Compton scattering, radiation pressure and expansion, conduction, alpha escape, burn time.
- An E_F/T column flags where electron degeneracy breaks the classical formulas.

## Numbers
At T = 148 keV the single-temperature fusion/X-ray ratio is 0.41, so a burning sphere must be about 1.8 optical
depths in radius. Rows are electron densities; "x solid" is relative to solid boron (n_e = 6.4e29 m^-3).

| n_e (m^-3) | x solid | R_burn | rho R (g/cm^2) | radiation / matter energy | heating energy (J) | E_F/T |
|---|---|---|---|---|---|---|
| 1e32 | 156 | 14 m | 3.3e5 | 1.1e3 | 8.2e25 | 0.01 |
| 1e33 | 1,560 | 14 cm | 3.3e4 | 1.1e2 | 8.3e19 | 0.02 |
| 1e34 | 15,600 | 1.4 mm | 3.3e3 | 11 | 9.0e13 | 0.11 |
| 1e35 | 156,000 | 14 um | 330 | 1.1 | 1.6e8 | 0.49 |
| 1e36 | 1.6e6 | 0.14 um | 33 | 0.11 | 860 | 1.93 (formulas invalid) |

At 272 keV the same pattern is shifted to larger sizes; at 81 and 500 keV the ratio is worse (0.17 and 0.24).

## What it means
- Trapping the X-rays does give a size above which p-B11 out-produces its loss, unlike the thin case.
- But below about 1e35 electrons per m^3 the radiation field holds 10-1000 times more energy than the fuel. The
  heating energy only becomes laboratory-sized (MJ or less) near 1e35-1e36 m^-3, i.e. 2e5-2e6 g/cm^3, where
  electrons are already degenerate and the formulas here stop holding.
- For scale [recall]: the densest laboratory implosions reach roughly 1e3 g/cm^3, and a burning DT hot spot needs
  rho R of about 0.3 g/cm^2. Trapped-radiation p-B11 needs rho R of 30-300 and densities 100-1000 times higher.
- For the author's goal (small and clean): X-ray trapping is a route for stellar-like densities, not for a small
  device at reachable density. AI reading; the burn time and expansion are not yet checked.

## Status
Sandbox, no claim. Not UET-distinct: Kirchhoff's law and the blackbody surface loss are standard physics; the
general conclusion matches the field's view that p-B11 needs non-thermal help [recall].
