# Can a vitrified tardigrade protein keep 99 % integrity at 1500 K? (2026-12-13)

Topic 0.38 is one of the author's future ideas (0.27-0.39). `Code/03_Research/Research_Bio_Material_Comparison.py`
says tardigrade disordered proteins (TDPs) in a glass state keep 99.4 % "data integrity" at a 1500 K thermal surge,
from `integrity = 1 - (T / 20000)^2`. This note checks bond breaking. AI work in autonomous mode. Level: none
(sandbox, L0).

## Physics in words first

- A protein is a chain held together by covalent bonds. Heat makes atoms shake; now and then a shake is strong
  enough to break a bond. The chance grows steeply with temperature (Arrhenius): each bond survives on average
  exp(Ea / kT) / A, where Ea is the energy needed and A is how often the bond tries.
- A glass state (what TDPs and sugars form when a tardigrade dries out) stops the chain from unfolding and keeps
  water away. It protects against drying and moderate heat. It does not make covalent bonds stronger.
- Extreme cases: dried tardigrades survive brief exposure to about 150 degC (423 K) [recall]; in the field, proteins
  and other organic matter char (pyrolyse) by several hundred degrees Celsius [recall].

## Where 99.4 % comes from

- The legacy formula is a typed parabola with a typed 20000 K scale; the "standard protein" curve uses a typed rate
  0.05 per kelvin. Neither is a kinetic model (`LEGACY_UNREVIEWED`).

## Numbers (script `Code/03_Research/protein_thermal_lifetime.py`)

| Activation energy Ea | Bond lifetime at 1500 K | at 423 K | One-hour lifetime reached at |
| --- | --- | --- | --- |
| 1.6 eV | 2.4e-8 s | 1.2e6 s (14 days) | 487 K |
| 2.6 eV | 5.4e-5 s | 9.5e17 s | 791 K |

Ea of 1.6-2.6 eV comes from recalled protein-pyrolysis activation energies of 150-250 kJ/mol [recall]; the attempt
rate 1e13 per second is an AI choice. A protein has hundreds of backbone bonds, so it loses its first bond hundreds
of times sooner than these per-bond lifetimes.

## What this means

- At 1500 K every backbone bond breaks within microseconds or less. No protein, glassy or not, keeps its structure
  there; "data" stored in the protein's shape or sequence is destroyed. Vitrification is a defence up to a few
  hundred kelvin above room temperature, not against a 1500 K surge.
- The author's goal (living or bio-made parts that survive harsh conditions) stays open by the routes the field
  uses: protecting the biology with an inorganic or ceramic shield and thermal insulation, and using
  bio-templated minerals (bone-like hydroxyapatite, silica) that tolerate heat far better than proteins [recall].
  Not UET-distinct: Arrhenius kinetics.
