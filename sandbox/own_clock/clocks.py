"""R3 (core/MAIN_LOGIC_DRAFT.md): every system burns by its own clock. Sandbox, L0.

Store F, burn P, sink T on the system's own clock; stationary field, alpha = own clock rate / far clock rate. Far description of a static
system: life F/(alpha P), energy alpha F, power alpha^2 P, temperature alpha T. Time ratios at one place, counts and entropy do not change.
Checked by tracing light in Painleve-Gullstrand time, where the redshift is not put in by hand."""
import numpy as np
from scipy.integrate import quad, solve_ivp

c, yr = 299792458.0, 3.15576e7


def far_view(M, r, R, F, P, T, n=40):
    """Static source at r emits n flashes of energy F/n during its own life F/P; a static clock at R receives them."""
    v = lambda x: np.sqrt(2 * M / x)
    flight = quad(lambda x: 1 / (1 - v(x)), r, R, limit=800, epsabs=1e-12, epsrel=1e-12, points=[2 * r, 10 * r])[0]
    a, A = np.sqrt(1 - 2 * M / r), np.sqrt(1 - 2 * M / R)
    arrive = (np.arange(n + 1) * (F / P) / n / a + flight) * A
    s = solve_ivp(lambda t, y: [1 - v(y[0]), -y[1] * np.sqrt(2 * M) / 2 * y[0] ** -1.5], (0, flight), [r, 1.0], rtol=1e-11, atol=1e-13)
    energy = lambda x, p: p * (1 - v(x)) / np.sqrt(1 - 2 * M / x)
    ratio = energy(s.y[0, -1], s.y[1, -1]) / energy(r, 1.0)
    life = arrive[-1] - arrive[0]
    return dict(alpha=a / A, life=life, energy=F * ratio, power=F * ratio / life, entropy=F * ratio / (ratio * T))


if __name__ == "__main__":
    for r in (2.2, 3, 6, 50):
        d = far_view(1, r, 1e4, F=10, P=2, T=0.5)
        a = d["alpha"]
        print(f"r={r:5}: alpha {a:.5f}  ratios to formula: life {d['life']*a/5:.7f} energy {d['energy']/a/10:.7f} power {d['power']/a**2/2:.7f} entropy {d['entropy']/20:.7f}")
    GMs, GMe = 1.32712440018e20, 3.986004418e14
    print("\nclock lag 1 - alpha and years per 1e10 yr (illustrative textbook sizes, not fitted)")
    for n, x in (("Earth surface", GMe / 6.371e6 / c**2), ("Earth orbital motion 29.8 km/s", 0.5 * (29.8e3 / c) ** 2), ("Sun surface", GMs / 6.957e8 / c**2),
                 ("galaxy well ~(v/c)^2, 220 km/s", (220e3 / c) ** 2), ("cluster well ~(v/c)^2, 1000 km/s", (1e6 / c) ** 2),
                 ("white dwarf 0.6 Msun 8500 km", 0.6 * GMs / 8.5e6 / c**2), ("neutron star 1.4 Msun 12 km", 1 - np.sqrt(1 - 2.8 * GMs / 12e3 / c**2)),
                 ("orbit at 6GM/c^2", 1 - np.sqrt(0.5))):
        print(f"  {n:34s} {x:9.2e} {x*1e10:11.3g} yr")
    print("Earth centre against surface, uniform ball, 4.54e9 yr:", round(0.5 * GMe / 6.371e6 / c**2 * 4.54e9, 2), "yr (published, real density: 2.5)")
    print("\n'now' of two observers in relative motion differs by v d/c^2; share of 13.8 Gyr")
    for v, d, n in ((1.5, 2.5e6, "1.5 m/s, 2.5 Mly"), (30e3, 1e5, "30 km/s, 1e5 ly"), (600e3, 3.26e9, "600 km/s, 1 Gpc")):
        t = v / c * d
        print(f"  {n:18s} {t:9.3g} yr  {t/13.8e9:.1e}")
    print("\ngrowth rate g at which a lag changes a ratio of counts by e in 1e10 yr:", {x: 1 / (x * 1e10) for x in (5e-7, 1e-6, 1e-5)})
