"""One map of every p-B11 route studied in topic 0.32: best figure of merit, what is needed, the shortfall factor
and what closes the route (2026-12-14).

Physics in words: each route has one number that must reach a line (gain 1, multiplication 1, fusion power equal
to X-ray loss, or a needed count). This script recomputes that number with the route's own script where it is
cheap, at the route's most favourable setting, and quotes it from the route's note where the computation is long
or depends on external values (marked "note"). The shortfall is needed / best, so 1 means on the line.
It also records which loss closes each route, to see whether one mechanism dominates.
Nothing new is modelled here; every number comes from a 0.32 script or note. Not UET-distinct.
Note: Doc/SUMMARY_PB11_ROUTE_MAP_2026-12-14.md.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import beam_target_pb11_gain as bt
import hot_target_beam_gain as ht
import hot_ion_electron_balance as hb
import relativistic_brems_pb11_margin as rb
import alpha_proton_avalanche as av
import colliding_beam_pb11_gain as cb

def routes():
    out = []
    out.append(("lattice screening (solid)", "effective energy per pair (keV)", 0.8, 9.0, "electron screening too weak", "note"))
    out.append(("muon-bound proton", "reactions per muon", 83.0, 691.0, "muon lifetime and cost", "note"))
    g = bt.thick_yield(0.675, bt.sigma_gamow) * bt.Q / 0.675
    out.append(("proton beam into cold boron", "beam gain", g, 1.0, "electron drag", "computed"))
    out.append(("laser-driven record shot (+10x)", "shot gain", 7.7e-4, 1.0, "electron drag (beam-target limit)", "note"))
    out.append(("proton beam into 100 keV boron plasma", "beam gain (heating not paid)", ht.gain(100.0), 1.0,
                "drag on boron ions + heating cost", "computed"))
    m = max(hb.p_fus(sv) / rb.p_brems_rel(rb.solve_te(t, sv, 15.0, rb.p_brems_rel)) for t, sv in hb.TABLE)
    out.append(("thermal plasma, X-rays escape", "fusion / X-ray power", m, 1.0, "electron bremsstrahlung (relativistic)", "computed"))
    out.append(("thermal plasma, X-rays trapped", "density for lab-scale heating (g/cm^3)", 1e3, 2.4e5,
                "radiation field energy a T^4", "note (1e3 g/cm^3 achieved [recall])"))
    tab = av.p_fuse_table(10.0, 0.2, av.sigma_flat)
    kmax = max(3 * 2900 * av.p_interp(tab, e) / e for e in range(25, 1857, 5))
    out.append(("alpha-proton avalanche, 10 keV", "multiplication k (any scattering)", kmax, 1.0,
                "electron drag on alphas and protons", "computed"))
    gcb = max(1 / (1 / cb.g_ion(e, 1.2, 10.0) + 1 / cb.g_e(e, 1.2, 100.0)) for e in (0.6, 1.0, 2.0, 3.0))
    out.append(("colliding beams, 100 keV electrons", "gain (1.2 b, lnL 10)", gcb, 1.0,
                "Coulomb scattering + electron drag", "computed"))
    return out

if __name__ == "__main__":
    rows = routes()
    print("route | figure of merit | best | needed | shortfall | closed by | source")
    for name, fom, best, need, why, src in sorted(rows, key=lambda r: r[3] / r[2]):
        print(f"{name} | {fom} | {best:.3g} | {need:.3g} | {need/best:.3g} | {why} | {src}")
    n_e = sum("electron" in r[4] for r in rows)
    print(f"\nroutes closed (at least partly) by electrons: {n_e} of {len(rows)}")
