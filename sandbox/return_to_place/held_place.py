"""How much place does a body hold, and what happens to it when the body burns? (sandbox, L0, no claim)

Physics in words
    Space pushes everything apart (constant dark energy, density rho_L). A body pulls. Near it the pull wins: what is
    let go at rest there comes to it. Far from it the push wins: what is let go is carried off. Between them is an edge
    r0, and what lies inside is the place the body holds. It holds it by its energy, all of it, burnable or not.
    When it burns, the light carries energy away; once the light is past the edge the held place is smaller.

[AI derivation] A lone body in space with a cosmological constant (Schwarzschild-de Sitter): r'' = -G M/r^2 + H^2 r
exactly in own time, so r0^3 = G M/H^2, and with H^2 = 8 pi G rho_L/3
        V = (4 pi/3) r0^3 = M / (2 rho_L)          every joule holds the same volume
        burning F and sending it away:  dV = -F / (2 rho_L c^2)
Added up over everything in the universe, phi = (rho_m + 2 rho_light)/(2 rho_L) is the share of space held, and the
equation of the universe reads
        a''/a = H_L^2 (1 - phi)                    space speeds up by the share that nobody holds
Light holds twice what matter of the same energy does, but its hold dies out as 1/a: burning turns a lasting hold into
a fading one, smaller than before once space has doubled.

Known pieces: r0 = zero-gravity radius (Chernin et al.; mean density 2 rho_L: Bisnovatyi-Kogan & Chernin 1206.1433),
largest turnaround radius (Pavlidou & Tomaras 1310.1920), horizon heat (Gibbons & Hawking 1977). The light around a
steady source: core/03_lanes/persistence/uet_burn_gravity.py.

Run: python sandbox/return_to_place/held_place.py   (a few seconds)
"""
import numpy as np
from scipy.integrate import solve_ivp
from scipy.optimize import brentq

G, C, HBAR, KB = 6.6743e-11, 299792458.0, 1.054571817e-34, 1.380649e-23
H0, OM, OL = 67.4e3 / 3.0857e22, 0.315, 0.685           # Planck 2018
HL = H0 * np.sqrt(OL)
RHO = 3 * HL ** 2 / (8 * np.pi * G)
LY, M_SUN = 9.4607e15, 1.989e30


def edge(M):
    """Edge found from the exact metric, not from the closed form: where f = 1 - 2GM/rc^2 - H^2 r^2/c^2 is largest."""
    rs, h = 2 * G * M / C ** 2, HL / C
    return np.exp(brentq(lambda x: rs * np.exp(-2 * x) - 2 * h * h * np.exp(x), np.log(rs), np.log(1 / h)))


def let_go(r, burnt, t_pass=0.0, T=12.0):
    """Let go at rest at r (units: r0 = 1 before burning, time 1/H). Mass falls by `burnt` when the light passes."""
    f = lambda t, y: [y[1], -(1 - (burnt if t > t_pass else 0)) / y[0] ** 2 + y[0]]
    near = lambda t, y: y[0] - 0.05
    far = lambda t, y: y[0] - 20
    near.terminal = far.terminal = True
    s = solve_ivp(f, (0, T), [r, 0.0], events=(near, far), rtol=1e-10, atol=1e-12, max_step=0.05)
    return "comes to the body" if s.t_events[0].size else "carried off" if s.t_events[1].size else "undecided"


def horizon(M):
    """Cosmic horizon radius in c/H, as 1 - x with x solved directly (keeps small masses exact)."""
    m = G * M * HL / C ** 3
    return brentq(lambda x: (1 - x) * (2 * x - x * x) - 2 * m, 0, 0.3, xtol=1e-300, rtol=1e-15)


def main():
    print(f"dark energy: {RHO:.3e} kg per cubic metre")
    print("1. volume held against M/(2 rho_L), edge taken from the exact metric")
    for name, M in (("1 kg", 1.0), ("Earth", 5.972e24), ("Sun", M_SUN), ("2.5e12 Suns", 2.5e12 * M_SUN)):
        r = edge(M)
        print(f"   {name:<12} edge {r / 1e3:.4g} km = {r / LY:.4g} ly;  ratio {4 / 3 * np.pi * r ** 3 / (M / (2 * RHO)):.9f}")
    print(f"   one joule holds {1 / (2 * RHO * C ** 2) / 1e9:.3f} cubic km")

    print("\n2. let go at rest; one fifth of the body is then burnt and sent away; new edge", round(0.8 ** (1 / 3), 4))
    for r in (0.90, 0.92, 0.94, 0.98, 1.02):
        print(f"   r = {r}: no burning, {let_go(r, 0)};  burning, {let_go(r, 0.2)}")

    print("\n3. the held share and the speeding up of space")
    phi = lambda a: OM * a ** -3 / (2 * OL)
    H2 = lambda a: H0 ** 2 * (OM * a ** -3 + OL)
    worst = 0
    for a in np.geomspace(0.1, 10, 200):                   # a'' from a' = a H by differentiating, no rho + 3p used
        h = 1e-5 * a
        add = (((a + h) ** 2 * H2(a + h)) - ((a - h) ** 2 * H2(a - h))) / (4 * h)
        worst = max(worst, abs(add / a / HL ** 2 - (1 - phi(a))) / (1 + phi(a)))
    a1 = (OM / (2 * OL)) ** (1 / 3)
    print(f"   worst difference {worst:.1e}; share held today {phi(1):.3f}; all of it held, no speeding up, at z = {1 / a1 - 1:.3f}")

    print("\n4. burn a share e of the matter at a = 1: change of the held share, in units of e x share before")
    e = 1e-3
    for a in (1.0001, 1.5, 2.0, 4.0, 100.0):
        rm, rl = OM * (1 - e) * a ** -3, OM * e * a ** -4
        h = 1e-4 * a
        A2 = lambda b: b * b * (OM * (1 - e) * b ** -3 + OM * e * b ** -4 + OL)
        share = 1 - (A2(a + h) - A2(a - h)) / (4 * h) / a / OL
        print(f"   space grown {a:g}x: {(share / phi(a) - 1) / e:+.4f}   (law {2 / a - 1:+.4f})")

    print("\n5. light past the cosmic horizon: heat F at the temperature of the horizon")
    TdS = HBAR * HL / (2 * np.pi * KB)
    for M in (1e45, 1e48, 1e51):
        F = 1e-3 * M
        x0, x1 = horizon(M), horizon(M - F)
        dA = 4 * np.pi * (C / HL) ** 2 * (x0 - x1) * (2 - x0 - x1)
        print(f"   M = {M:.0e} kg: (area gained x k c^3/4 G hbar) / (F c^2/T) = {KB * dA * C ** 3 / (4 * G * HBAR) / (F * C ** 2 / TdS):.6f}")

    print("\n6. sizes")
    sun = 3.828e26 / C ** 2
    print(f"   Sun's light: {sun:.3g} kg/s, held place lost {sun / (2 * RHO):.3g} m^3/s; edge {edge(M_SUN) / LY:.0f} ly,"
          f" reached by the light after as many years")
    s = 6.76e-4
    print(f"   ten billion years of sunlight: {s:.2%} of the volume, edge moves in {edge(M_SUN) / LY * (1 - (1 - s) ** (1 / 3)):.3f} ly")
    print("   largest speed^2 bound at the edge / c^2, 3 (G M H/c^3)^(2/3): Sun",
          f"{3 * (G * M_SUN * HL / C ** 3) ** (2 / 3):.1e}, 2.5e12 Suns {3 * (G * 2.5e12 * M_SUN * HL / C ** 3) ** (2 / 3):.1e}")


if __name__ == "__main__":
    main()
