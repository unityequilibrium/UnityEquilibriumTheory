"""Can a million-nozzle atomic printer reach 3500 wafers per hour? Throughput check (topic 0.36, 2026-12-13).

1. Atoms in one monolayer of a 300 mm wafer: area times the Si(100) surface density 6.78e18 m^-2 [recall].
2. Rate per nozzle for 3500 wafers per hour with 1e6 nozzles (legacy SPEC_Orbital_Foundry_v1.md), per monolayer.
3. Path each nozzle must sweep per second to place atoms on a 0.1 nm grid over its share of the wafer.
4. Time for one monolayer at a scanning-probe placement rate of 1-100 atoms per second per tip (AI choice of range).
Not UET-distinct: counting. Note: Doc/NOTE_ATOMIC_PRINT_THROUGHPUT_2026-12-13.md.
"""
import numpy as np

AREA = np.pi * 0.15 ** 2   # m^2, 300 mm wafer
N_SURF = 6.78e18           # atoms per m^2, Si(100) [recall]
WPH, NOZZLES, PITCH = 3500.0, 1e6, 0.1e-9

if __name__ == "__main__":
    atoms = AREA * N_SURF
    per_nozzle = atoms * WPH / 3600 / NOZZLES
    print(f"atoms per monolayer per wafer: {atoms:.2e}")
    print(f"needed rate per nozzle at {WPH:.0f} WPH: {per_nozzle:.2e} atoms/s per monolayer")
    share = AREA / NOZZLES
    path = share / PITCH * WPH / 3600
    print(f"each nozzle's share {share*1e6:.3f} mm^2 ({np.sqrt(share)*1e6:.0f} um square); sweep {path:.0f} m/s at 0.1 nm pitch")
    for rate in (1.0, 100.0):
        t = atoms / NOZZLES / rate
        print(f"at {rate:.0f} atom/s per tip, one monolayer with 1e6 tips takes {t/86400/365.25:.2e} years")
