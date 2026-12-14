"""Can a 5 GHz surface-acoustic standing wave hold one silicon atom to 0.1 nm? (topic 0.34, 2026-12-13).

1. Node spacing of the standing wave, lambda / 2, with lambda = v / f (the legacy engine's 3900 m/s, 5 GHz).
2. Upper bound on the trap depth for an atom in an oscillating surface: the Kapitza (ponderomotive) potential
   U0 = m omega^2 u^2 / 4 for surface amplitude u, taken as 0.1 nm (AI choice, large for GHz SAW).
3. Thermal spread in a well U = U0 sin^2(k x): stiffness 2 U0 k^2, so sigma = sqrt(kT / (2 U0 k^2)).
4. Trap depth needed for sigma = 0.1 nm at 300 K.
Moving the node by a small phase step (the legacy picometre result) says where the well centre is, not how tightly
the atom sits in it. Not UET-distinct: classical mechanics and equipartition.
Note: Doc/NOTE_SAW_TRAP_PRECISION_2026-12-13.md.
"""
import numpy as np

KB, EV = 1.380649e-23, 1.602176634e-19
M_SI = 28.0855 * 1.66053906660e-27
V_SAW, F = 3900.0, 5e9
U_AMP = 0.1e-9  # m, surface displacement amplitude (AI choice)

def kapitza_depth_j(m, f, u):
    return m * (2 * np.pi * f) ** 2 * u ** 2 / 4

def thermal_sigma(u0_j, k, t=300.0):
    return np.sqrt(KB * t / (2 * u0_j * k ** 2))

if __name__ == "__main__":
    lam = V_SAW / F
    k = 2 * np.pi / lam
    print(f"wavelength {lam*1e9:.0f} nm, node spacing {lam/2*1e9:.0f} nm")
    u0 = kapitza_depth_j(M_SI, F, U_AMP)
    kt = KB * 300 / EV
    print(f"Kapitza depth bound at u = 0.1 nm: {u0/EV:.1e} eV = {u0/EV/kt:.1e} of kT at 300 K")
    print(f"thermal spread in that well: {thermal_sigma(u0, k)*1e6:.0f} um (node spacing {lam/2*1e6:.2f} um)")
    need = KB * 300 / (2 * k ** 2 * (0.1e-9) ** 2)
    print(f"depth needed for 0.1 nm spread at 300 K: {need/EV:.1e} eV (a Si-Si bond is about 2.3 eV [recall])")
