"""Can a proton beam fired into solid boron make more fusion energy than the beam carries? (topic 0.32, 2026-12-14).

The field's remaining low-temperature p-B11 route (after gamow_lattice_bound.py and the muon notes).
1. A proton entering boron at E0 slows by ionisation; while it slows it may fuse. Thick-target yield:
   Y(E0) = integral from 0 to E0 of n_B sigma(E) / S_stop(E) dE, with S_stop = -dE/dx.
2. Stopping: Bethe formula for protons in boron (Z = 5, A = 10.81, I = 76 eV [recall]), electronic only;
   Bethe fails below about 80 keV (its log turns negative near 35 keV), so below E_MATCH = 80 keV the stopping is
   taken as velocity-proportional, S(E) = S(E_MATCH) sqrt(E / E_MATCH) (Lindhard-type) [AI choice]. Near the
   stopping peak this is good only to tens of percent, so the yield is an order-of-magnitude figure.
3. Cross-section two ways:
   (a) Gamow form with constant S = 197 MeV b (Nevins-Swain C0, source-checked in the lattice note), with the
       centre-of-mass energy E_cm = E x 11/12; resonances ignored;
   (b) upper bound: sigma = 1.2 b at every energy (about the 675 keV resonance peak [recall]).
4. Energy gain G = Y x 8.68 MeV / E0.
Not UET-distinct: Bethe stopping and Gamow tunnelling. Note: Doc/NOTE_BEAM_TARGET_PB11_GAIN_2026-12-14.md.
"""
import math
ALPHA, AMU_KEV = 1 / 137.036, 931494.10
M_E = 0.51099895          # MeV
K = 0.307075              # MeV cm^2/mol
Z_T, A_T, I_EV, RHO = 5, 10.81, 76.0, 2.34
N_B = RHO / A_T * 6.02214076e23 * 0.80      # 11B atoms per cm^3 (natural abundance 80 % [recall])
Q = 8.68                  # MeV

E_MATCH = 0.08

def bethe(e_mev):
    """Electronic stopping of a proton in boron, MeV per cm (Bethe, no shell or density corrections)."""
    gamma = 1 + e_mev / 938.272
    b2 = 1 - 1 / gamma ** 2
    arg = 2 * M_E * b2 * gamma ** 2 / (I_EV * 1e-6)
    return K * Z_T / A_T / b2 * (math.log(arg) - b2) * RHO

def stopping(e_mev):
    if e_mev >= E_MATCH:
        return bethe(e_mev)
    return bethe(E_MATCH) * math.sqrt(e_mev / E_MATCH)

def sigma_gamow(e_mev):
    e_cm = e_mev * 11 / 12 * 1e3                          # keV
    mu = 1 * 11 / 12 * AMU_KEV
    eta = 5 * ALPHA * math.sqrt(mu / (2 * e_cm))
    return 197e3 / e_cm * math.exp(-2 * math.pi * eta) * 1e-24   # cm^2

def thick_yield(e0, sigma, n=4000, e_min=1e-4):
    y, de = 0.0, (e0 - e_min) / n
    for i in range(n):
        e = e_min + (i + 0.5) * de
        y += N_B * sigma(e) / stopping(e) * de
    return y

if __name__ == "__main__":
    for e0 in (0.1, 0.3, 0.675, 1.0, 2.0):
        rng = sum((e0 - 1e-4) / 2000 / stopping(1e-4 + (i + 0.5) * (e0 - 1e-4) / 2000) for i in range(2000))
        ya, yb = thick_yield(e0, sigma_gamow), thick_yield(e0, lambda e: 1.2e-24)
        print(f"E0 {e0:5.3f} MeV: range {rng*1e4:6.2f} um, S_stop {stopping(e0)*1e-4:.2f} MeV/um, "
              f"Y(a) {ya:.2e}, Y(b) {yb:.2e}, gain (a) {ya*Q/e0:.2e}, gain (b) {yb*Q/e0:.2e}")
    y1, y2 = thick_yield(1.0, sigma_gamow, 2000), thick_yield(1.0, sigma_gamow, 4000)
    print(f"grid check at 1 MeV: {abs(y2-y1)/y2:.1e}")
