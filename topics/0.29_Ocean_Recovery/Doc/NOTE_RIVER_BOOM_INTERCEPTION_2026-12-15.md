# River booms: catching plastic before it breaks up (2026-12-15)

Question: with measured boom retention and the measured spread of river emissions, what share of the plastic flowing to the sea can passive river booms intercept, and how does that compare with cleaning the ocean's microplastic?

Script: `Code/03_Research/river_boom_interception.py`. Sandbox, no claim. Not UET-distinct.

## Physics
- A boom uses the river's own current, so it needs almost no energy per kilogram, unlike filtering.
- A boom holds only what floats and what its shape catches. Blettler et al. 2023 measured about 37 % for a C-shaped boom and under 10 % for a slash shape. Retention was 100 % for foam trays and cups, 20-40 % for wrappers, and 0 % for plates, spoons, straws and fishing line.
- If retention depends on item type, booms in series add nothing for items that no boom holds.

## Results
- River inflow is 0.8-2.7 Mt/yr (Meijer et al. 2021, more than 1000 rivers for 80 %). That is 200-675 times the garbage patch's whole microplastic stock (4000 t, earlier wave), every year.
- Share of world river inflow intercepted with booms on all the top rivers:

| Booms in series | C-shape (37 %) | slash shape (10 %) |
|---|---|---|
| 1 | 29.6 % | 8.0 % |
| 3 | 29.6-60.0 % | 8.0-21.7 % |
| 5 | 29.6-72.1 % | 8.0-32.8 % |

  The low end is the item-type limit and the high end assumes random retention. The field test points to the low end.
- One C-shaped boom on each top river catches 237-799 kt/yr, which is 59-200 times the patch's microplastic stock each year.
- The AI guess written before the run (at most about a third of the inflow, yet more than any ocean microplastic cleanup) matched.

## Reading for topic 0.29
- Across the three microplastic waves: filtering microplastic costs 3-700 times its own energy wherever it is measured.
- A passive boom costs almost nothing and catches the plastic before it fragments. Its ceiling, about 30 % of world inflow per boom line, is set by which items it can hold, not by how many booms there are.
- So the field's lever is boom shape and item design (keeping plates, straws and line out of rivers), not ocean filtering.

## Checks
- With one boom, the two series models agree.
- At n = 200, random retention reaches 1.000000 while the item-type limit stays at 0.370000.
- Mass balance closes exactly.

## Limits
- Meijer et al. quote an uncertainty of about 4x either way per river and count only larger floating items. The lead authors work for The Ocean Cleanup, which funded the study.
- The item mass shares behind the 37 % are not known here.
