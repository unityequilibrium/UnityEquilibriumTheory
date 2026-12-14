"""What energy gain does the record laser-driven p-B11 shot reach, and does the beam-target bound explain it? (topic 0.32, 2026-12-14).

Author's goal for 0.32 (in chat, 2026-12-14): small, clean fusion. Small hot or beam-driven devices are in scope.
1. Record shot: 1e11 alpha particles from a sub-nanosecond 600 J laser on a thick boron nitride target at PALS
   (Giuffrida et al., Phys. Rev. E 101, 013204 (2020); ELI Beamlines news page, read 2026-12-14). The authors
   explain it as beam-driven fusion: laser-accelerated protons fuse inside a warm, solid-density boron plasma.
   ELI also names a further 10-fold rise by target optimisation as a prospect.
2. Each p-B11 reaction makes 3 alphas and 8.68 MeV. Gain G = (N_alpha / 3) x 8.68 MeV / E_laser.
3. Cross-check with beam_target_pb11_gain.py: a proton beam into cold boron gives G_beam of about 1e-3, so a laser
   shot should give G about eta x 1e-3, with eta the laser-to-proton energy conversion (scanned 1-20 %,
   AI choice; not taken from the paper).
Not UET-distinct: reaction counting. Note: Doc/NOTE_LASER_PB11_SHOT_GAIN_2026-12-14.md.
"""
MEV = 1.602176634e-13
N_ALPHA, E_LASER, Q = 1e11, 600.0, 8.68
G_BEAM = 1e-3

if __name__ == "__main__":
    reactions = N_ALPHA / 3
    e_fus = reactions * Q * MEV
    g = e_fus / E_LASER
    print(f"reactions {reactions:.2e}, fusion energy {e_fus*1e3:.1f} mJ, gain {g:.1e}")
    print(f"with the named 10-fold target gain: {10*g:.1e}; shortfall to G = 1: {1/(10*g):.0f} times")
    for eta in (0.01, 0.05, 0.1, 0.2):
        print(f"beam-target estimate at laser-to-proton {eta*100:.0f} %: G = {eta*G_BEAM:.1e}")
    print(f"implied laser-to-proton conversion if G_beam = 1e-3: {g/G_BEAM*100:.0f} %")
