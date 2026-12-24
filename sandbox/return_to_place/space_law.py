"""Does Einstein's equation alone give the law of R24? (sandbox, L0, no claim)

R24 used one law for a small body: D p/d tau = -k (what it sends out takes mass away and pushes it). Here that law is
not assumed. The metric below is a body of changing mass m(u) that accelerates at alpha(u) and sends out light, in
space with a cosmological constant L (Podolsky 0806.2966 eq. 12; L = 0: Kinnersley 1969). Einstein's equation is worked
out from scratch and asked what it demands of the light.

    G + L g = 8 pi T,   T = (n^2/r^2) k k,   G = c = 1

Then: energy sent out = -dm/du and momentum sent out = alpha m, both from the light the equation demands. So the energy
and the push need no law of their own; the body's own bending of space and L change nothing in them.

Run: python sandbox/return_to_place/space_law.py   (well under a minute)
"""
import sympy as sp

u, r, th, ph, L = sp.symbols("u r theta phi Lambda", real=True)
m, al = sp.Function("m")(u), sp.Function("alpha")(u)
X = (u, r, th, ph)


def ricci(g):
    gi = g.inv().applyfunc(sp.simplify)
    G = [[[sp.expand(sum(gi[a, d] * (sp.diff(g[d, b], X[c]) + sp.diff(g[d, c], X[b]) - sp.diff(g[b, c], X[d]))
                         for d in range(4)) / 2) for c in range(4)] for b in range(4)] for a in range(4)]
    R = sp.zeros(4)
    for b in range(4):
        for c in range(b, 4):
            e = sum(sp.diff(G[a][b][c], X[a]) - sp.diff(G[a][b][a], X[c])
                    + sum(G[a][a][d] * G[d][b][c] - G[a][c][d] * G[d][b][a] for d in range(4)) for a in range(4))
            R[b, c] = R[c, b] = sp.simplify(e)
    return R, gi


def main():
    s, c = sp.sin(th), sp.cos(th)
    H2 = 1 - 2 * m / r - L * r ** 2 / 3 - 2 * al * r * c - al ** 2 * r ** 2 * s ** 2
    g = sp.Matrix([[-H2, -1, al * r ** 2 * s, 0], [-1, 0, 0, 0], [al * r ** 2 * s, 0, r ** 2, 0], [0, 0, 0, r ** 2 * s ** 2]])
    R, gi = ricci(g)
    S = sp.simplify(sum(gi[a, b] * R[a, b] for a in range(4) for b in range(4)))
    E = (R - g * S / 2 + L * g).applyfunc(sp.simplify)
    print("curvature scalar:", S, "  (4 Lambda: light adds none)")
    print("parts of G + L g that are not zero:", [(str(X[a]), str(X[b])) for a in range(4) for b in range(a, 4) if E[a, b] != 0])
    n2 = sp.simplify(E[0, 0] * r ** 2 / (8 * sp.pi))
    print("light demanded: 4 pi n^2 =", sp.expand(4 * sp.pi * n2))
    ball = lambda f: sp.simplify(sp.integrate(sp.integrate(sp.expand(f) * s, (th, 0, sp.pi)), (ph, 0, 2 * sp.pi)))
    print("energy sent out per own time  :", ball(n2))
    print("momentum sent out along axis  :", ball(n2 * c))


if __name__ == "__main__":
    main()
