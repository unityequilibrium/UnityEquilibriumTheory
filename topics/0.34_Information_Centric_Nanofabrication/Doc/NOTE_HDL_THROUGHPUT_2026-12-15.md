# Hydrogen depassivation lithography throughput (2026-12-15)

Question: at the write speeds reported for STM hydrogen depassivation lithography (HDL) on silicon, what area per second does one tip pattern, and how does that change the previous wave's build times?

Script: `Code/03_Research/hdl_throughput.py`. Sandbox, no claim. Not UET-distinct: serial-write throughput.

## Physics
HDL writes a mask rather than carrying atoms. The tip strips the hydrogen cap in a sweep, and dopants or films later attach only where it is gone. So it can draw lines instead of stopping at each atom.

## Inputs (search)
- Zyvex: a 500 nm pattern in under 5 minutes; a high-bias mode at 10 V, 0.5 nA, 20 nm/s.
- Efficiency is about 10x higher near 30 V (patent).
- Atom-precise repair takes about 10 s per dangling bond (Achal et al.).
- The line width, 2-5 nm, is an AI choice.

## Results
- Fast mode: 40-100 nm^2/s = 272-680 sites/s, which is 245-1530x the kilobyte-memory rate of the previous wave.

| Patterned area, one tip | Time |
|---|---|
| 1 um^2 (a small quantum device) | 2.8-6.9 h |
| 100 um x 100 um | 3.2-7.9 years |
| 1 mm^2 | 317-792 years |

- Atom-precise repair at 0.1 sites/s is slower than the vacancy memory (0.09-0.23x). Speed and atomic exactness trade against each other.
- The AI guess before the run (a few hundred times faster; 1 mm^2 in centuries; fine for micrometre devices) matched.

## Reading
Probe lithography now spans from single atoms to micrometre devices within a working day per tip. Patterning a full mm^2 needs hundreds of parallel tips for a year, and bulk material stays out of reach. This settles the throughput question of topic 0.34: probe methods suit quantum and prototype devices, not mass making.

## Checks
- At 20 nm/s a 500 nm line takes 25 s, so the reported 5-minute pattern held about 12 such passes. That is consistent.
- The area rate is linear in width.
