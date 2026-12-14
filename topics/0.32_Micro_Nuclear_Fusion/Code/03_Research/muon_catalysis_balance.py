"""Can muon-catalysed d-t fusion pay for its muons? (topic 0.32, 2026-12-14).

Follows gamow_lattice_bound.py: electrons cannot screen enough; a muon (207 electron masses) shrinks the molecule
about 200 times, so d-t fuse in the muonic molecule without heat. This is the field's working cold-fusion route.
1. Fusions per muon X = 1 / (w_s + 1 / (lambda_c tau)): the muon is lost either by sticking to the alpha
   (probability w_s per fusion) or by decaying (lifetime tau = 2.2 us) while cycles run at rate lambda_c.
   Measured w_s about 0.3-0.5 % (newer) and about 1 % (Jackson 1957 estimate); best measured X about 150
   (Jones, LAMPF) [as quoted by Wikipedia and Oxford thesis excerpts, 2026-12-14]. lambda_c scanned [AI choice].
2. Energy: 17.6 MeV per d-t fusion. Cost about 6 GeV of electricity per muon (Wikipedia, "best recent
   estimates") and about 4.7-6 GeV of beam per muon (Oxford thesis excerpt). Heat to electricity 40 % [AI choice].
3. X needed: thermal breakeven X = C / 17.6 MeV; electric breakeven X = C / (0.4 x 17.6 MeV).
4. p-B11 with a muon (proposal in arXiv 2606.01551: a p-mu atom hit by a 11B nucleus): screening scale
   Z_B e^2 / a_pmu, with a_pmu the p-mu Bohr radius (reduced mass 186 m_e), compared with the 9.0 keV needed in
   gamow_lattice_bound.py; and fusions per muon needed at 8.68 MeV per p-B11 reaction.
Not UET-distinct: standard muon-catalysed fusion kinetics. Note: Doc/NOTE_MUON_CATALYSIS_BALANCE_2026-12-14.md.
"""
TAU = 2.197e-6
Q_DT = 17.6          # MeV
COST = 6000.0        # MeV of electricity per muon
ETA = 0.4

def fusions_per_muon(w_s, lam_c):
    return 1.0 / (w_s + 1.0 / (lam_c * TAU))

if __name__ == "__main__":
    for w in (0.009, 0.005, 0.003, 0.0):
        row = ", ".join(f"lam {l:.0e}: {fusions_per_muon(w, l):5.0f}" for l in (1e8, 3e8, 1e9))
        print(f"sticking {w*100:.1f} %: {row}")
    print(f"thermal breakeven X = {COST/Q_DT:.0f}; electric breakeven X = {COST/(ETA*Q_DT):.0f}")
    x = 150
    print(f"at X = {x}: heat {x*Q_DT/1e3:.2f} GeV per muon, electric gain {x*Q_DT*ETA/COST:.2f}")
    m_e, m_mu, m_p = 0.51099895, 105.6583755, 938.272088   # MeV
    mu_red = m_mu * m_p / (m_mu + m_p)
    a_pmu = 52917.721 * m_e / mu_red                       # fm (Bohr radius 52917.7 fm)
    u = 5 * 1.43996 / a_pmu * 1e3                          # keV, e^2 = 1.44 MeV fm
    print(f"p-mu radius {a_pmu:.0f} fm (reduced mass {mu_red/m_e:.0f} m_e); boron screening scale {u:.1f} keV vs 9.0 keV needed")
    print(f"p-B11 per muon: thermal breakeven X = {COST/8.68:.0f}, electric X = {COST/(ETA*8.68):.0f}")
