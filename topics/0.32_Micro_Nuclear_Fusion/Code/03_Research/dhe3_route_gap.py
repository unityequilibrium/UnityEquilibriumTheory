"""The small clean D-He3 route in one table, against what the field has achieved (topic 0.32, 2026-12-14).

Collects the requirement found in the D-He3 waves (dhe3_lawson_size, dhe3_cyclotron, dhe3_two_temperature,
channeling_share_dhe3, proton_orbit_channeling_dhe3) and sets it beside measured values from the field.

Physics in words: the D-He3 device needs four things at once: hot ions (about 90-100 keV), high plasma pressure for
its field (beta about 0.5), a strong field (10-20 T), and heat held long enough (n_i tau_E about 6e20-1e21 m^-3 s,
or chi = a^2 / tau_E below 0.3-0.5 m^2/s at a radius of 12 proton orbits). Tokamaks hold heat best but run at low
beta; mirrors and field-reversed configurations (FRCs) run at high beta but have held heat for milliseconds. The
gap is the product of what no single device type has yet combined.

Achieved values (as printed in the sources read; nothing downloaded):
  - Wurzel and Hsu 2022 (arXiv:2105.10954), table of measured parameters: JT-60U 1998 E31872 T_i 16.8 keV,
    tau_E 0.69 s, n tau_E 3.3e19; TFTR 1995 #83546 T_i 43 keV, n tau_E 1.8e19; C-2W (FRC) 2021 #118340 T_i 3.5 keV,
    n 1.3e19, tau_E 0.005 s; GDT (mirror) 2018 T 0.45 keV, n 1.1e19, tau_E 0.0006 s; START (spherical tokamak) 1998
    tau_E 0.003 s.
  - Anikeev et al. 2015 (Materials 8, 8452), GDT experiment: beta 0.6, plasma radius 14 cm, B0 0.34 T, mean ion energy
    10 keV, T_e up to 0.9 keV with ECRH.
  - Minor radii for chi = a^2/tau_E of tokamaks and C-2W are recalled, not read [recall]: JT-60U about 0.9 m,
    C-2W separatrix radius about 0.4 m.
chi here is the crude a^2 / tau_E used in the earlier waves, not a transport analysis. Not UET-distinct.
Note: Doc/SUMMARY_DHE3_ROUTE_GAP_2026-12-14.md.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import dhe3_two_temperature as tt
import proton_orbit_channeling_dhe3 as po

FIELD = [  # name, T_i keV, n tau_E m^-3 s, a m, tau_E s, beta, B T, source
    ("JT-60U 1998 (tokamak)", 16.8, 3.3e19, 0.9, 0.69, None, None, "Wurzel-Hsu 2022; a [recall]"),
    ("TFTR 1995 (tokamak)", 43.0, 1.8e19, None, None, None, None, "Wurzel-Hsu 2022"),
    ("C-2W 2021 (FRC)", 3.5, 1.3e19 * 0.005, 0.4, 0.005, None, None, "Wurzel-Hsu 2022; a [recall]"),
    ("GDT 2018/2015 (mirror)", 10.0, 1.1e19 * 0.0006, 0.14, 0.0006, 0.6, 0.34, "Wurzel-Hsu 2022; Anikeev 2015"),
]

def requirement(k_orbits, eta, b=10.0, beta=0.5, r=0.9):
    rp = po.rho(14.7e3, po.M_P, 1, b)
    a = k_orbits * rp
    cap = po.energy_capture(a, b)
    best = None
    for t_i in range(50, 101, 10):
        s = tt.solve(t_i, b, beta, r, a, eta=eta, capture=cap)
        if s and (best is None or s[1] < best[2]):
            best = (t_i, s[0], s[1])
    n_i = tt.powers(best[0], best[1], b, beta, r, a, eta=eta, capture=cap)[0]
    return a, best[0], best[2], a * a * n_i / best[2], n_i

if __name__ == "__main__":
    print("check: requirement at 12 orbits, eta 0.5 reproduces the previous wave (5.74e20, chi 0.470):")
    req = {}
    for k, eta in ((6, 0.0), (6, 0.5), (12, 0.0), (12, 0.5)):
        req[(k, eta)] = requirement(k, eta)
        a, t_i, nt, chi, n_i = req[(k, eta)]
        print(f"   {k:2d} orbits, eta {eta}: radius {a:.3f} m at 10 T ({a/2:.3f} m at 20 T), T_i {t_i} keV, n_i {n_i:.2e},"
              f" n_i tau_E {nt:.2e}, chi {chi:.3f} m^2/s, tau_E {nt/n_i:.2f} s")
    print("\nfield achieved | T_i (keV) | n tau_E | chi = a^2/tau_E (m^2/s) | beta | B (T)")
    for name, t, nt, a, tau, beta, b, src in FIELD:
        chi = a * a / tau if a and tau else None
        print(f"   {name:24s} | {t:5.1f} | {nt:.1e} | {chi if chi is None else round(chi, 2)} | {beta} | {b}   [{src}]")
    print("\ngap factors (needed / achieved) for the 12-orbit, eta 0.5 device (10 T):")
    a, t_i, nt, chi, n_i = req[(12, 0.5)]
    for name, t, ntf, af, tau, beta, b, src in FIELD:
        chif = af * af / tau if af and tau else None
        parts = [f"T_i x{t_i/t:.1f}", f"n tau_E x{nt/ntf:.0f}"]
        if chif:
            parts.append(f"chi must fall x{chif/chi:.1f}")
        if beta:
            parts.append(f"beta x{0.5/beta:.2f}")
        if b:
            parts.append(f"B x{10.0/b:.0f}")
        print(f"   vs {name:24s}: " + ", ".join(parts))
