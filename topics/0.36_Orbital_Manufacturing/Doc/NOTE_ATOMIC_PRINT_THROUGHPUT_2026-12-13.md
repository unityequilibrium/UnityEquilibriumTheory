# Can a million-nozzle atomic printer reach 3500 wafers per hour? (2026-12-13)

Topic 0.36 is one of the author's future ideas (0.27-0.39). `Doc/SPEC_Orbital_Foundry_v1.md` sets a target of
3500 wafers per hour from a "1-Million Nozzle Array" that prints at 10.8 pm precision (topic 0.34). The topic's
simulation is a profile-threshold wrapper, not a physical model. This note counts atoms. AI work in autonomous
mode. Level: none (sandbox, L0).

## Physics in words first

- A printer that places atoms one at a time must place every atom of every layer. Its speed is the number of atoms
  divided by the number of heads times the rate per head.
- Lithography is fast for a different reason: light exposes a whole field of billions of features at once, and
  chemistry (deposition, etching) then moves atoms in bulk. No atom is placed individually.
- Extreme cases: a single scanning-probe tip places atoms at roughly one to a hundred per second [AI choice of
  range, from recall]; an EUV scanner patterns about two hundred wafers per hour [recall].

## Numbers (script `Code/03_Research/atomic_print_throughput.py`)

| Quantity | Value |
| --- | --- |
| Atoms in one monolayer of a 300 mm wafer | 4.8e17 |
| Rate per nozzle for 3500 wafers per hour (1e6 nozzles) | 4.7e11 atoms/s, per monolayer |
| Each nozzle's share of the wafer | 0.071 mm^2 (266 um square) |
| Sweep speed over that share on a 0.1 nm grid | 687 m/s |
| One monolayer with 1e6 tips at 1 / 100 atoms per second | 15000 / 150 years |

The Si(100) surface density is marked [recall]. A real device stack is many monolayers thick, so these times are
lower bounds.

## What this means

- The target needs each nozzle to place about half a trillion atoms per second and its tip to move at near the speed
  of sound in air, on a 0.1 nm grid. At scanning-probe rates the same array needs centuries per monolayer. The
  3500 wafers per hour is a typed target (`LEGACY_UNREVIEWED`).
- Atom-by-atom placement is a tool for prototypes and quantum devices, not for volume [recall]. Throughput comes
  from parallel physics: exposure, self-assembly and growth that place many atoms per step.
- The author's goal (an orbital foundry that runs itself) stays open by the routes the field studies for space
  manufacturing: crystal growth and fibre drawing in microgravity, additive manufacturing of large parts, and
  bulk deposition [recall]. Not UET-distinct: counting.
