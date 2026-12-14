"""Can a cooled reef stay cool while the tide flushes it? (topic 0.29, 2026-12-14).

radiative_cooling_budget.py (2026-12-13) found the sky-window ceiling is 148 W/m^2 at 300 K, that about 100 W/m^2 is
the practical figure, and that the legacy "12 degC" came from a typed rate applied to 11 cm of water. Its next step
was to try the calculation on a real reef, with area, depth and tides. That is this wave.

Physics in words: a reef lagoon is not a bucket. The tide swaps its water with the open ocean, so a cooling panel
does not keep working on the same parcel. Cooling only accumulates while the water stays. The lagoon settles where
the heat removed per square metre equals the heat carried in by the water exchange, which makes the steady
temperature drop proportional to the residence time and inversely proportional to depth:
    dT = q tau / (rho c h).
A floating cover does two things at once, and the shading is the larger of them: it removes the sunlight that would
have entered (a few hundred W/m^2 averaged over the day) and adds its own radiated output (at most 148 W/m^2).
[AI expectation before the numbers: shading beats radiative cooling, and the achievable drop in a flushed lagoon is a
fraction of a degree, short of the 1 degC that matters for bleaching.]

Sourced numbers (web search 2026-12-14, read not downloaded):
  - Dongsha Atoll: residence time 3.6 h near the reef crest and 8.6 h near the lagoon;
  - Lizard Island, Great Barrier Reef: lagoon flushing from a few hours to 10 days, longer when wind is low, and
    about 22 h during the 2016 bleaching event (which followed about 8 degree heating weeks), from which the authors
    judged flushing had little influence on bleaching there;
  - the field notes heat builds up where high air temperature meets long residence time.
[recall]: seawater density 1025 kg/m^3 and heat capacity 3990 J/kg/K; daily-average absorbed sunlight at a tropical
reef about 200 W/m^2; the bleaching threshold about 1 degC above the maximum monthly mean (not confirmed by the
search, which did not return the NOAA definition).
Not UET-distinct: a heat budget. Note: Doc/NOTE_REEF_COOLING_RESIDENCE_2026-12-14.md.
"""
RHO = 1025.0        # kg/m^3 [recall]
CP = 3990.0         # J/kg/K [recall]
Q_RADIATIVE = 100.0  # W/m^2, practical sky-window cooling (previous wave)
Q_CEILING = 148.0    # W/m^2, the 300 K ceiling (previous wave)
Q_SUN = 200.0        # W/m^2, daily-average absorbed sunlight [recall]
H_AIR = 30.0         # W/m^2/K, sea-surface heat exchange with the air, sensible plus latent [recall]

SITES = {  # name: residence time in hours
    "Dongsha reef crest": 3.6,
    "Dongsha lagoon": 8.6,
    "Lizard Island, 2016 bleaching": 22.0,
    "Lizard Island, calm weather": 240.0,
}

def steady_drop(q, tau_h, depth, cap=True):
    """Steady temperature drop (K) of a flushed lagoon under a net heat removal q (W/m^2).

    Flushing is not the only way heat returns: once the water is colder than the air, sensible heat and reduced
    evaporation push back at about H_AIR per kelvin. That sets a ceiling of q / H_AIR which no residence time can
    beat, so the linear result is capped by it.
    """
    linear = q * tau_h * 3600.0 / (RHO * CP * depth)
    return min(linear, q / H_AIR) if cap else linear

def cooling_time(depth, dt, q):
    """Hours to cool a still column of water by dt (K)."""
    return RHO * CP * depth * dt / q / 3600.0

if __name__ == "__main__":
    # check 1: units and the previous wave's figure (about 2.5-5 K at 100 W/m^2) for a shallow still column
    print(f"check 1 m of water, 1 day, 100 W/m^2: {steady_drop(Q_RADIATIVE, 24.0, 1.0):.2f} K "
          f"(previous wave quoted 2.5-5.0 K for its still case)")
    # check 2: the two routes must agree -- the drop after one residence time equals the steady drop
    print(f"check consistency: cooling 2 m by {steady_drop(Q_RADIATIVE, 8.6, 2.0):.3f} K takes "
          f"{cooling_time(2.0, steady_drop(Q_RADIATIVE, 8.6, 2.0), Q_RADIATIVE):.1f} h (should equal the 8.6 h residence)")
    # check 3: the legacy claim, read back -- what depth would give 12 K at 100 W/m^2 in a day?
    print(f"check legacy numbers: 12 degC in 24 h at 100 W/m^2 needs "
          f"{Q_RADIATIVE * 24 * 3600 / (RHO * CP * 12.0) * 100:.0f} cm of water, and the previous wave's 0.8 K/h rate "
          f"needs {Q_RADIATIVE / (RHO * CP * 0.8 / 3600) * 100:.0f} cm (it quoted 11 cm)")
    # check 4: the air-exchange cap must bite for long residence times
    print(f"check air-exchange cap: 240 h at 2 m gives {steady_drop(Q_RADIATIVE, 240.0, 2.0, cap=False):.1f} K "
          f"uncapped but {steady_drop(Q_RADIATIVE, 240.0, 2.0):.1f} K capped (ceiling q/H_AIR)")

    print("\nsteady temperature drop of a flushed lagoon (K):")
    print(f"   {'site':32s} {'residence':>10s} " + "".join(f"{d:>9.1f} m" for d in (0.5, 1.0, 2.0, 5.0)))
    for label, tau in SITES.items():
        row = "".join(f"{steady_drop(Q_RADIATIVE, tau, d):10.2f}" for d in (0.5, 1.0, 2.0, 5.0))
        print(f"   {label:32s} {tau:8.1f} h {row}")

    print("\nshading against radiating, 2 m deep (K of steady drop):")
    for label, tau in SITES.items():
        print(f"   {label:32s} radiating alone {steady_drop(Q_RADIATIVE, tau, 2.0):5.2f} | "
              f"shading alone {steady_drop(Q_SUN, tau, 2.0):5.2f} | both {steady_drop(Q_SUN + Q_CEILING, tau, 2.0):5.2f}")

    print("\nwhat it takes to hold 1 degC (the bleaching-relevant margin [recall]) at 2 m depth:")
    for label, tau in SITES.items():
        need = RHO * CP * 2.0 * 1.0 / (tau * 3600.0)
        print(f"   {label:32s} needs {need:6.0f} W/m^2 removed continuously "
              f"({'within reach of shading plus radiating' if need <= Q_SUN + Q_CEILING else 'beyond shading plus radiating'})")
