"""What do measured tardigrade heat-survival times say about 1500 K? (topic 0.38, 2026-12-15)

Question (one sentence): from two measured survival points of dried tardigrades (tuns), what activation energy
governs their heat death, and what survival time does it give at 151 degC, 103 degC and the legacy 1500 K?

Physics in words, before the numbers:
- Heat damage is a thermally activated process: its rate grows as exp(-Ea / kT). If one process dominates, the
  time to kill half the animals scales as exp(Ea / kT), and two measured (time, temperature) pairs fix Ea.
- The earlier wave (protein_thermal_lifetime.py) assumed bond activation energies of 1.6-2.6 eV. The field's
  pyrolysis studies give apparent values of about 70-230 kJ/mol (0.73-2.4 eV) for protein-rich materials
  (search results), which overlaps.
- Measured tuns (search results; Scientific Reports 2020, PMC7518453): half survive 82.7 degC for 1 h and half
  survive 63.1 degC for 24 h.
- Expected (AI guess, before the run): Ea near 1.5-2 eV, inside the earlier range; at 1500 K the half-life is
  far below a microsecond, so the legacy 99 % integrity is off by many orders of magnitude; the old reports of
  survival at 151 degC for minutes may not fit the same line.

AI derivation: t50(T) = t_ref exp[(Ea/k)(1/T - 1/T_ref)], two points give Ea = k ln(t1/t2) / (1/T1 - 1/T2).
Extrapolating far above the measured 63-83 degC assumes one process all the way up, which is an assumption; a
faster process would appear at high T, so the extrapolated times are upper bounds. Not UET-distinct.
"""
import math

K_B = 8.617333262e-5  # eV/K
T1, T1_H = 82.7 + 273.15, 1.0
T2, T2_H = 63.1 + 273.15, 24.0
LEGACY_T = 1500.0


def activation_energy():
    return K_B * math.log(T2_H / T1_H) / (1 / T2 - 1 / T1)


def t50_seconds(t, ea):
    return T1_H * 3600 * math.exp(ea / K_B * (1 / t - 1 / T1))


def main():
    ea = activation_energy()
    print(f"Activation energy from the two survival points: {ea:.3f} eV = {ea * 96.485:.0f} kJ/mol")
    print(f"  earlier wave assumed 1.6-2.6 eV; field pyrolysis apparent values 0.73-2.4 eV\n")
    for label, t in (("151 degC (old reports: minutes to 30 min)", 151 + 273.15),
                     ("103 degC (Hengherr: almost all die above)", 103 + 273.15),
                     ("1500 K (legacy 99 % integrity)", LEGACY_T)):
        s = t50_seconds(t, ea)
        print(f"  {label:44s}: half dead after {s:.3g} s")

    print("\nChecks:")
    print(f"  back to 82.7 degC: {t50_seconds(T1, ea) / 3600:.6f} h (1); to 63.1 degC: {t50_seconds(T2, ea) / 3600:.6f} h (24)")
    # Doubling the time ratio adds k ln2 / (1/T2 - 1/T1) to Ea.
    ea2 = K_B * math.log(48) / (1 / T2 - 1 / T1)
    print(f"  Ea(48 h) - Ea(24 h): {ea2 - ea:.6f} eV vs k ln2 / dT^-1 {K_B * math.log(2) / (1 / T2 - 1 / T1):.6f} eV")


if __name__ == "__main__":
    main()
