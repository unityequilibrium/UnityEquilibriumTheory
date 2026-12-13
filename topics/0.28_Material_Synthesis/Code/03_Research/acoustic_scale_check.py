"""Can a 432 MHz sound wave set the twist angle of bilayer graphene? Scale check (topic 0.28, 2026-12-13).

1. Wavelength of the drive in graphene, v / f, against the moire period of a 1.1 degree twist, a / (2 sin(theta/2)).
2. Frequency a sound wave would need for its wavelength to match that moire period.
3. Elastic energy per carbon atom at a strain eps, (1/2) E eps^2 V_atom, against k T at a CVD temperature.
4. Strain needed for that energy to reach k T.
Inputs are textbook values marked [recall]. Not UET-distinct: continuum elasticity and lattice geometry.
Note: Doc/NOTE_ACOUSTIC_SCALE_CHECK_2026-12-13.md.
"""
import numpy as np

KB_EV = 8.617333262e-5
EV = 1.602176634e-19
V_LA = 21000.0        # m/s, in-plane longitudinal sound speed of graphene, the legacy engine's value [recall]
A_LATTICE = 0.246e-9  # m, graphene lattice constant [recall]
E_YOUNG = 1.0e12      # Pa, Young's modulus of graphene [recall]
T_INTERLAYER = 0.335e-9  # m, interlayer spacing used as the sheet thickness [recall]
AREA_ATOM = np.sqrt(3) / 2 * A_LATTICE ** 2 / 2  # m^2 per carbon atom (two atoms per cell)

def moire_period(theta_deg):
    return A_LATTICE / (2 * np.sin(np.radians(theta_deg) / 2))

def strain_energy_ev(eps):
    return 0.5 * E_YOUNG * eps ** 2 * AREA_ATOM * T_INTERLAYER / EV

if __name__ == "__main__":
    lam = V_LA / 432e6
    L = moire_period(1.1)
    print(f"432 MHz wavelength in graphene {lam*1e6:.1f} um; 1.1 deg moire period {L*1e9:.1f} nm; ratio {lam/L:.0f}")
    print(f"sound frequency whose wavelength equals the moire period: {V_LA/L/1e12:.2f} THz")
    kt = KB_EV * 1300.0
    for eps in (1e-4, 1e-3):
        e = strain_energy_ev(eps)
        print(f"strain {eps:.0e}: {e:.2e} eV per atom = {e/kt:.1e} of kT at 1300 K ({kt:.3f} eV)")
    eps_kt = np.sqrt(kt / strain_energy_ev(1.0))
    print(f"strain whose elastic energy per atom equals kT at 1300 K: {eps_kt*100:.1f} %")
