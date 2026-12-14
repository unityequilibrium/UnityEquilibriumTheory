"""How much channeled share does the small D-He3 device need? (topic 0.32, 2026-12-14).

dhe3_two_temperature.py found that sending all charged product energy to the ions makes the floor device 3.3 times
easier. The field calls this alpha channeling: waves take energy from the fast fusion products and give it to the
fuel ions before the products slow down on electrons. Field map: Doc/LITERATURE_MAP_ALPHA_CHANNELING_2026-12-14.md.

Physics in words: a wave tuned to the fast products' gyration and drift can pull energy out of them while moving
them outward (they then leave as cold ash). If that wave is damped on the fuel ions, the energy goes to the ions
instead of the electrons. Only part of each product's energy can be extracted, and only part of the products meet
the wave, so the channeled share eta is less than 1.

Field model: ion heating from products = P_ch [f_i + eta (1 - f_i)], with f_i the collisional ion share (Stix);
Parisi, Diallo and Cook 2026 (arXiv:2607.25313) eq. (14). Field values of eta: single wave about 0.09 (Parisi 2026,
velocity-space solver, D-T alphas); two-wave and mirror calculations 0.5-0.7 (Herrmann and Fisch 1997, Fisch and
Herrmann 1994, Ochs et al. 2022 as cited by Parisi 2026). All for alphas; for the 14.7 MeV D-He3 proton no study
was found, so applying the same eta to it is an AI extrapolation.

Method: floor device of dhe3_cyclotron.py (10 T, beta 0.5, R 0.9, radius 3 proton orbits); for each eta, best T_i
on a 5 keV grid from 40 to 100 keV; report T_e, n_i tau_E and the allowed heat diffusivity chi = a^2 n_i / (n_i tau_E).
Not UET-distinct.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dhe3_lawson_size as ls
import dhe3_two_temperature as tt

B, BETA, R = 10.0, 0.5, 0.9
A = 3 * ls.rho_product(B)

def best(eta):
    out = None
    for t_i in range(40, 101, 5):
        s = tt.solve(t_i, B, BETA, R, A, eta=eta)
        if s and (out is None or s[1] < out[2]):
            out = (t_i, s[0], s[1], s[2])
    return out

if __name__ == "__main__":
    s0 = tt.solve(70, B, BETA, R, A)
    s0e = tt.solve(70, B, BETA, R, A, eta=0.0)
    s1 = tt.solve(70, B, BETA, R, A, gi=1.0)
    s1e = tt.solve(70, B, BETA, R, A, eta=1.0)
    print(f"check eta 0 = previous self-consistent: {s0e[1]:.4e} vs {s0[1]:.4e}; eta 1 = all to ions: {s1e[1]:.4e} vs {s1[1]:.4e}")
    print(f"floor device: B {B:.0f} T, beta {BETA}, R {R}, radius {A:.3f} m")
    print(" eta | best T_i (keV) | T_e (keV) | ion share of product energy | n_i tau_E (m^-3 s) | chi allowed (m^2/s)")
    for eta in (0.0, 0.09, 0.3, 0.5, 0.7, 1.0):
        t_i, t_e, nt, g = best(eta)
        n_i = tt.powers(t_i, t_e, B, BETA, R, A, eta=eta)[0]
        print(f"  {eta:4.2f} | {t_i:3d} | {t_e:5.1f} | {g:.2f} | {nt:.2e} | {A*A*n_i/nt:.4f}")
