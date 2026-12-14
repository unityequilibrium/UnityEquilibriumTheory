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
