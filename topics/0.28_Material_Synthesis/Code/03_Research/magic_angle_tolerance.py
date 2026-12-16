"""How exact must the twist be for magic-angle graphene, and what does the field achieve? (topic 0.28, 2026-12-15)

Question (one sentence): in the Bistritzer-MacDonald model, how fast does the flat band's Dirac velocity grow
back as the twist moves away from the magic angle, and does the field's measured 0.1 degree disorder already sit
at the edge of that window?

Physics in words, before the numbers:
- Two graphene sheets twisted by a small angle form a moire pattern of period a / (2 sin(theta/2)), 12.8 nm
  near 1.1 degrees. Electrons hop between the sheets with strength w; the ratio of that hopping to the kinetic
  energy across one moire cell, alpha = w / (hbar v k_theta), sets the physics.
- In the Bistritzer-MacDonald continuum model (PNAS 2011) the renormalised Dirac velocity is
  v*/v = (1 - 3 alpha^2) / (1 + 6 alpha^2), which vanishes at alpha = 1/sqrt(3): the first magic angle. Since
  alpha is proportional to 1/theta, a small change in angle changes alpha by the same fraction, and the velocity
  grows back linearly with the miss.
- The field (Uri et al. 2020, Nature; search results): global twist control to about 0.1 degree, but local
  variation up to 0.1 degree even in the best devices, correlated with worse transport.
- Expected (AI guess, before the run): a 0.1 degree miss at about 1 degree brings the velocity back to roughly a
  fifth of the bare graphene value, which is no longer flat; so the 0.1 degree disorder is the field's real
  limit, and an acoustic method would have to beat it, not merely reach 1.1 degrees.

Values [recall]: interlayer hopping w = 110 meV, graphene Fermi velocity 1.0e6 m/s, lattice constant 0.246 nm.
Not UET-distinct. The legacy acoustic-alignment claim was checked in acoustic_scale_check.py.
"""
import math

HBAR_V = 6.582119569e-16 * 1.0e6 * 1e9  # eV nm (hbar in eV s times v in m/s, to nm)
W = 0.110          # eV [recall]
A = 0.246          # nm [recall]
K_DIRAC = 4 * math.pi / (3 * A)


def k_theta(theta_deg):
    return 2 * K_DIRAC * math.sin(math.radians(theta_deg) / 2)


def alpha(theta_deg):
    return W / (HBAR_V * k_theta(theta_deg))


def velocity_ratio(theta_deg):
    a2 = alpha(theta_deg) ** 2
    return (1 - 3 * a2) / (1 + 6 * a2)


def magic_angle():
    k = W / (HBAR_V / math.sqrt(3))  # k_theta at alpha = 1/sqrt(3)
    return math.degrees(2 * math.asin(k / (2 * K_DIRAC)))


def moire_period(theta_deg):
    return A / (2 * math.sin(math.radians(theta_deg) / 2))


def main():
    tm = magic_angle()
    print(f"First magic angle with w = {W * 1000:.0f} meV: {tm:.3f} deg, moire period {moire_period(tm):.2f} nm")
    print(f"Moire period at 1.1 deg: {moire_period(1.1):.2f} nm\n")
    for d in (-0.2, -0.1, -0.05, -0.02, 0.0, 0.02, 0.05, 0.1, 0.2):
        th = tm + d
        print(f"  miss {d:+.2f} deg ({th:.3f} deg): v*/v = {velocity_ratio(th):+.3f}, period {moire_period(th):.2f} nm")
    print(f"\nSlope near the magic angle: d(v*/v)/d(theta) = "
          f"{(velocity_ratio(tm + 1e-4) - velocity_ratio(tm - 1e-4)) / 2e-4:.3f} per degree")

    # Kinetic energy across a moire cell, hbar v* k_theta, against the Coulomb energy of one moire cell,
    # e^2 / (4 pi eps0 eps_r L), with eps_r 4-10 for hBN encapsulation and gates [recall]: the band counts as
    # flat (interaction-dominated) while the first is smaller.
    print("\nKinetic vs Coulomb energy per moire cell:")
    for d in (0.02, 0.05, 0.1, 0.2):
        th = tm + d
        kin = abs(velocity_ratio(th)) * HBAR_V * k_theta(th) * 1000
        coul = [1.439964 / (eps * moire_period(th)) * 1000 for eps in (10.0, 4.0)]
        print(f"  miss {d:+.2f} deg: kinetic {kin:5.1f} meV, Coulomb {coul[0]:5.1f}-{coul[1]:5.1f} meV")

    print("\nChecks:")
    print(f"  alpha at the magic angle: {alpha(tm):.12f} vs 1/sqrt(3) {1 / math.sqrt(3):.12f}")
    print(f"  velocity ratio at large angle (10 deg): {velocity_ratio(10.0):.4f} (tends to 1 when layers decouple)")
    print(f"  small-angle period a/theta at 1 deg: {A / math.radians(1.0):.4f} vs exact {moire_period(1.0):.4f} nm")


if __name__ == "__main__":
    main()
