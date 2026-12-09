"""Wave SD1 (topic 0.13): the Sun's trace as Sigma, I and D side by side, in SI units.

Question (author, chat 2026-12-09: "คำนวณระบบจริง", then "คำนวณเลย"): for one real system, how large are the
entropy production Sigma, the system-environment mutual information I and the environment's displacement from
equilibrium D, and how does each change with time? The author's three phrases map to them: "using energy writes
information" -> Sigma, "what reaches us later" -> I, "potential difference" -> D (AI reading, field map
topics/0.13_Thermodynamic_Bridge/Doc/LITERATURE_MAP_SIGMA_I_D_2026-12-09.md). System chosen by the AI: the Sun.

Established models used (the field has every piece; this wave puts the Sun's numbers into them):
- Sigma = I + D for a system and a reservoir that starts canonical at T0 (Esposito, Lindenberg & Van den Broeck 2010,
  New J. Phys. 12, 013013; abstract read, explicit form recalled): Sigma = Delta S_sys + Q/T0,
  I = Delta S_sys + Delta S_env (initially uncorrelated, unitary joint evolution), D = Q/T0 - Delta S_env.
- I is bounded by Araki-Lieb, I <= 2 S_sys, so it does not grow with time while Sigma does (Ptaszynski & Esposito
  2019, PRL 123, 200603; abstract read).
- Blackbody radiation carries entropy (4/3) E / T (Planck); its exergy relative to surroundings at T0 is
  Ex = E [1 - (4/3) x + (1/3) x^4], x = T0/T (Petela 1964 [recall]).
- Sackur-Tetrode entropy of an ideal gas.

Two readings of the environment's entropy (both reported; neither is chosen):
  coarse: Delta S_env = the entropy the light carries, (4/3) L t / T_s. Then I_c = Delta S_sun + (4/3) L t / T_s
          and D_c = L t / T0 - (4/3) L t / T_s. Here I_c grows with t; it is the light's entropy, not a readable record.
  fine:   unitary system + field, I_f <= 2 S_sun (Araki-Lieb) and D_f = Sigma - I_f >= Sigma - 2 S_sun.

Results [AI derivation; checked in core/05_tests/physics/test_sun_sigma_i_d.py]
1. Per second, light leaves with (4/3) L / T_s = 8.84e22 J/K (9.24e45 bits/s); Sigma grows at L / T0 = 1.40e26 J/K
   (1.47e49 bits/s). D_c / Sigma = 1 - (4/3) T0/T_s = 0.99937 at every time (Delta S_sun neglected).
2. Per unit time Petela's exergy over T0 is Ex/T0 = D_c + (1/3) L T0^3 / T_s^4: the two differ only by the entropy of
   equal-energy radiation at T0, a relative 2e-10.
3. S_sun (Sackur-Tetrode, uniform mean density, T scanned 1e6-1.5e7 K) is 2.7e35-3.7e35 J/K; the cap I_f <= 2 S_sun
   equals Sigma after t_x = 2 S_sun T0 / L = 120-170 years; over the Sun's age (Sigma = 2.0e43 J/K) I_f / Sigma <= 4e-8.
4. Both readings agree that D carries almost all of Sigma while the light travels; D becomes Sigma when the light is
   absorbed by colder matter. The Earth intercepts 4.5e-10 of it.
5. The coarse reading has a limit: D_c >= 0 only while T0 <= (3/4) T_s, because light carries (4/3) E/T_s, more
   entropy than E/T_s. Esposito's D is a relative entropy and never negative, so for a warm environment the light's
   entropy is not the environment's entropy change; Petela's exergy, (x-1)^2 (x^2+2x+3)/3 >= 0, stays valid.
   For the Sun and space x = 4.7e-4, far inside the limit.

What this does NOT fix: the actual I (what an observer can read) is model dependent; only bounds are given. Delta S_sun
is taken as zero (scanned +-S_sun in the scan). The Sun is a blackbody at T_s; space is a reservoir at T0 = 2.7255 K;
uniform-density Sackur-Tetrode is an AI choice. Not UET-distinct: standard radiation thermodynamics and
information thermodynamics; UET adds only the reading of the author's words as Sigma, I, D.
"""

from __future__ import annotations

import math

K_B = 1.380649e-23
H = 6.62607015e-34
C = 2.99792458e8
SIGMA_SB = 5.670374419e-8
M_P = 1.67262192e-27
M_E = 9.1093837e-31
M_ALPHA = 6.6446573e-27
LN2 = math.log(2.0)

# Solar and cosmic inputs (IAU 2015 nominal values; Fixsen 2009 CMB temperature)
L_SUN = 3.828e26
T_SUN = 5772.0
R_SUN = 6.957e8
M_SUN = 1.98847e30
T_CMB = 2.7255
AGE_SUN = 4.57e9 * 3.15576e7
AU = 1.495978707e11
R_EARTH = 6.371e6


def light_entropy_rate(lum: float, t_s: float) -> float:
    """Entropy per second carried by blackbody light of power lum from a surface at t_s: (4/3) lum / t_s."""
    return 4.0 * lum / (3.0 * t_s)


def ledger(lum: float, t_s: float, t0: float, t: float, ds_sys: float = 0.0) -> dict:
    """Esposito split with the coarse environment entropy (light entropy) after time t."""
    q = lum * t
    ds_env = light_entropy_rate(lum, t_s) * t
    sigma = ds_sys + q / t0
    i_c = ds_sys + ds_env
    d_c = q / t0 - ds_env
    return {"sigma": sigma, "I": i_c, "D": d_c}


def petela_exergy_fraction(t0: float, t_s: float) -> float:
    x = t0 / t_s
    return 1.0 - 4.0 * x / 3.0 + x ** 4 / 3.0


def planck_entropy_flux_numeric(t_s: float, n: int = 20000) -> float:
    """Entropy flux per unit area of a blackbody surface, integrated over the Planck spectrum (second route).

    Photon entropy per mode k[(1+n)ln(1+n) - n ln n], n = 1/(e^u - 1); flux = (2 pi k^4 T^3/(h^3 c^2)) int u^2 s(u) du.
    """
    total, umax = 0.0, 60.0
    du = umax / n
    for j in range(1, n + 1):
        for w, u in ((1.0, (j - 1) * du), (4.0, (j - 0.5) * du), (1.0, j * du)):
            if u <= 0.0:
                continue
            occ = 1.0 / math.expm1(u)
            s = (1.0 + occ) * math.log1p(occ) - occ * math.log(occ)
            total += w * u * u * s
    total *= du / 6.0
    return 2.0 * math.pi * K_B ** 4 * t_s ** 3 / (H ** 3 * C ** 2) * total


def thermal_wavelength(mass: float, temp: float) -> float:
    return H / math.sqrt(2.0 * math.pi * mass * K_B * temp)


def sackur_tetrode(n_part: float, volume: float, mass: float, temp: float, g: float = 1.0) -> float:
    """Entropy (J/K) of n_part classical ideal-gas particles with internal degeneracy g."""
    lam = thermal_wavelength(mass, temp)
    return n_part * K_B * (math.log(g * volume / (n_part * lam ** 3)) + 2.5)


def sun_entropy(temp: float, x_h: float = 0.70, y_he: float = 0.28) -> float:
    """Sackur-Tetrode entropy of the Sun as a uniform, fully ionised H/He plasma at temperature temp (AI choice)."""
    vol = 4.0 / 3.0 * math.pi * R_SUN ** 3
    n_p = x_h * M_SUN / M_P
    n_a = y_he * M_SUN / M_ALPHA
    n_e = n_p + 2.0 * n_a
    return (sackur_tetrode(n_p, vol, M_P, temp, 2.0) + sackur_tetrode(n_a, vol, M_ALPHA, temp, 1.0)
            + sackur_tetrode(n_e, vol, M_E, temp, 2.0))


def fine_bound_time(s_sys: float, lum: float, t0: float) -> float:
    """Time after which the Araki-Lieb cap 2 S_sys on I falls below Sigma = L t / T0."""
    return 2.0 * s_sys * t0 / lum


def earth_fraction() -> float:
    return math.pi * R_EARTH ** 2 / (4.0 * math.pi * AU ** 2)


def bits(entropy: float) -> float:
    return entropy / (K_B * LN2)
