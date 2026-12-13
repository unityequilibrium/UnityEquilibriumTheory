"""Can a vitrified tardigrade protein keep 99 % integrity at 1500 K? Bond-breaking lifetime check (topic 0.38, 2026-12-13).

1. Legacy formula: integrity = 1 - (T / 20000)^2 for TDP proteins (typed 20000 K), giving 99.4 % at 1500 K.
2. Lifetime of a backbone bond against thermal breaking, tau = exp(Ea / kT) / A, with Ea = 1.6-2.6 eV (protein
   pyrolysis activation energies of about 150-250 kJ/mol [recall]) and an attempt rate A = 1e13 per second
   (AI choice, a typical bond vibration rate).
3. Temperature at which tau equals one hour for each Ea.
A glass state slows unfolding and reactions with water; it does not raise the strength of covalent bonds.
Not UET-distinct: Arrhenius kinetics. Note: Doc/NOTE_PROTEIN_THERMAL_LIFETIME_2026-12-13.md.
"""
import numpy as np

KB_EV, A = 8.617333262e-5, 1e13

def lifetime_s(ea_ev, t):
    return np.exp(ea_ev / (KB_EV * t)) / A

def t_for_lifetime(ea_ev, tau):
    return ea_ev / (KB_EV * np.log(A * tau))

if __name__ == "__main__":
    print(f"legacy TDP integrity at 1500 K: {1 - (1500/20000)**2:.4f}")
    for ea in (1.6, 2.6):
        print(f"Ea {ea} eV: bond lifetime at 1500 K {lifetime_s(ea, 1500):.1e} s, at 423 K {lifetime_s(ea, 423):.1e} s; "
              f"one-hour lifetime at {t_for_lifetime(ea, 3600):.0f} K")
