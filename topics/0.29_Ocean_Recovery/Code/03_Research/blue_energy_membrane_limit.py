"""How much power can one square metre of membrane take from river water meeting the sea?

Question (one sentence): is the legacy 1000 W/m^2 (10^15 pores x 1 pW) reachable, given the energy that mixing
river and sea water actually releases and the resistance of the dilute river side?

Physics in words, before the numbers:
- Salt wants to spread from the sea (0.6 M) into the river (0.01 M). An ion-selective membrane lets only one
  sign of ion through, so the spreading carries charge and drives a current. The voltage per membrane is set by
  the concentration ratio alone: (RT/F) ln(600/10), about 0.1 V. No pore design changes it.
- Power is that voltage times the current, and the current must also pass through the river-water channel. River
  water is a poor conductor, about 50 times worse than seawater, so the river channel's resistance caps the
  current. Halving the channel gap halves that resistance; making the pores better does not help.
- A second cap: the ions must reach the membrane from the sea side by diffusion through a boundary layer. At a
  high current the sea side next to the membrane runs out of salt (concentration polarisation).
- The energy per cubic metre of river water is fixed by thermodynamics, about 0.7-0.8 kWh, whatever the device.
- Expected size (AI guess, before the run): a few W/m^2 for real channel gaps, near the field's 1-5 W/m^2
  benchmark, so the legacy 1000 W/m^2 is two to three orders of magnitude too high.

Nearest field model: reverse electrodialysis (Veerman et al. 2009; Nernst membrane potential, ohmic cell-pair
resistance, diffusion-limited current). The field's large-area results cluster at 1-2.5 W/m^2 and nanopore
arrays lose about three orders of magnitude of power density when scaled up (search results; arXiv 2606.17012).
Not UET-distinct. The legacy line "Axiom 2 Geometric Coherence prevents ion jamming" has no derivation behind it
and is LEGACY_UNREVIEWED, as are its typed 1e15 pores and 1 pW per pore.

Values [recall]: molar conductivity of dilute NaCl 118 S cm^2/mol at 25 C, seawater 5 S/m, membrane area
resistance 1 ohm cm^2, NaCl diffusion coefficient 1.5e-9 m^2/s. Activity coefficients are set to 1 (an
approximation that overstates the voltage a little at 0.6 M). Perfect selectivity is assumed, an upper bound.
"""
import math

R = 8.314462618
F = 96485.33212
T = 298.15
C_SEA = 600.0      # mol/m^3
C_RIVER = 10.0     # mol/m^3
LAMBDA_NACL = 118e-4  # S m^2/mol [recall]
KAPPA_SEA = 5.0       # S/m [recall]
R_MEMBRANE = 1e-4     # ohm m^2 (1 ohm cm^2) [recall]
D_NACL = 1.5e-9       # m^2/s [recall]
LEGACY_W = 1000.0     # W/m^2, typed in the legacy code


def membrane_voltage(c_hi=C_SEA, c_lo=C_RIVER):
    return R * T / F * math.log(c_hi / c_lo)


def mixing_energy_per_m3(c_hi=C_SEA, c_lo=C_RIVER):
    """Ideal-solution free energy released by mixing 1 m^3 of river water into an unlimited sea, J/m^3."""
    return 2 * R * T * ((c_hi - c_lo) - c_lo * math.log(c_hi / c_lo))


def cell_pair_resistance(gap):
    """Area resistance of one cell pair: two membranes, one river channel, one sea channel of the same gap."""
    kappa_river = LAMBDA_NACL * C_RIVER
    return 2 * R_MEMBRANE + gap / kappa_river + gap / KAPPA_SEA


def max_power_per_membrane_area(gap):
    """Matched-load power of one cell pair, OCV^2 / (4 R), divided by its two membranes."""
    ocv = 2 * membrane_voltage()
    return ocv ** 2 / (4 * cell_pair_resistance(gap)) / 2


def polarisation_power(delta):
    """Bound from the diffusion-limited current on the sea side, i_lim = F D c / delta, times the voltage."""
    i_lim = F * D_NACL * C_SEA / delta
    return i_lim * membrane_voltage()


def main():
    e = membrane_voltage()
    g = mixing_energy_per_m3()
    print(f"Voltage per ideal membrane: {e * 1000:.1f} mV")
    print(f"Mixing energy: {g / 1e6:.3f} MJ per m^3 of river water = {g / 3.6e6:.3f} kWh/m^3")

    print("\nOhmic limit (perfect membranes, matched load), per m^2 of membrane:")
    for gap_um in (50, 100, 200, 500):
        gap = gap_um * 1e-6
        print(f"  channel gap {gap_um:3d} um: R_pair {cell_pair_resistance(gap) * 1e4:6.2f} ohm cm^2, "
              f"P_max {max_power_per_membrane_area(gap):5.2f} W/m^2")

    print("\nPolarisation bound on the sea side:")
    for d_um in (10, 50, 100):
        print(f"  boundary layer {d_um:3d} um: P <= {polarisation_power(d_um * 1e-6):7.1f} W/m^2")

    print("\nLegacy 1000 W/m^2:")
    # Gap that would be needed with zero membrane resistance: solve OCV^2/(8 R) = 1000 for R, then R = gap/kappa.
    ocv = 2 * e
    r_needed = ocv ** 2 / (8 * LEGACY_W)
    print(f"  needs a cell-pair resistance of {r_needed * 1e4:.4f} ohm cm^2, "
          f"below the {2 * R_MEMBRANE * 1e4:.1f} ohm cm^2 of two membranes alone")
    print(f"  ratio to the 100 um ohmic limit: {LEGACY_W / max_power_per_membrane_area(100e-6):.0f}x")
    print(f"  river flow it would consume at full thermodynamic efficiency: {LEGACY_W / g * 1000:.3f} L/s per m^2")

    print("\nChecks:")
    # 1. Equal concentrations give no voltage and no energy.
    print(f"  equal concentrations: E {membrane_voltage(600, 600):.1e} V, G {mixing_energy_per_m3(600, 600):.1e} J/m^3")
    # 2. Matched load is the maximum: scan the load and compare.
    rp = cell_pair_resistance(100e-6)
    best = max(ocv ** 2 * x / (rp + x) ** 2 for x in [rp * k / 1000 for k in range(1, 5001)]) / 2
    print(f"  scanned maximum {best:.6f} vs OCV^2/(4R)/2 {max_power_per_membrane_area(100e-6):.6f} W/m^2")
    # 3. Chemical-potential identity: d(G per m^3)/d(c_river) must equal -(mu_salt,sea - mu_salt,river)
    #    = -2RT ln(c_sea/c_river), since each extra mole of river salt carries that much less free energy.
    h = 1e-3
    deriv = (mixing_energy_per_m3(C_SEA, C_RIVER + h) - mixing_energy_per_m3(C_SEA, C_RIVER - h)) / (2 * h)
    exact = 2 * R * T * (-1 - math.log(C_SEA / C_RIVER) + 1)
    print(f"  dG/dc_river numeric {deriv:.6f} vs analytic {exact:.6f} J/mol")


if __name__ == "__main__":
    main()
