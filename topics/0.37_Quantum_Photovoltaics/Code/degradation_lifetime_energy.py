"""What does the legacy 0.35 %/yr degradation mean over a module's life, against field rates? (topic 0.37, 2026-12-15)

Question (one sentence): over 25 and 30 years, how much lifetime energy and end-of-life power does a 0.35 %/yr
loss keep compared with the field's measured medians, and what does it imply for a "quantum" cell type with no
outdoor record?

Physics in words, before the numbers:
- Sunlight, heat and moisture slowly damage a module: UV yellows the encapsulant and breaks bonds, heat cycling
  cracks solder, moisture corrodes contacts. The output falls by a roughly steady fraction d each year, so the
  power in year t is (1 - d)^t and lifetime energy is the sum over the years.
- Field values (search results): crystalline silicon median 0.5 %/yr (784 rates, Jordan and Kurtz); NREL
  fleet median 0.48 %/yr in cooler climates and 0.88 %/yr in hotter ones; a later meta-analysis median 0.94,
  mean 1.1 %/yr. No outdoor perovskite or quantum-dot rate turned up.
- The legacy profile calls 0.35 %/yr "UV degradation"; field rates are total losses from all causes, of which
  UV is one part.
- Expected (AI guess, before the run): over 25 years, 0.35 %/yr keeps about 96 % of the energy of a module
  that never degrades, against about 94 % at 0.5 and about 89 % at 0.94; end-of-life power about 92 % against
  79 %. The legacy value is better than every field median, so it fits only the best silicon in cool climates,
  and nothing is known yet for quantum cells.

Nearest field model: constant-rate degradation (Jordan and Kurtz). Not UET-distinct.
The 0.35 %/yr and 29.8 % figures are LEGACY_UNREVIEWED.
"""
RATES = {"legacy 'UV'": 0.0035, "NREL cool climates": 0.0048, "c-Si median (Jordan & Kurtz)": 0.005,
         "NREL hot climates": 0.0088, "later meta-analysis median": 0.0094, "later meta-analysis mean": 0.011}


def lifetime_energy_share(d, years):
    return sum((1 - d) ** t for t in range(years)) / years


def end_power(d, years):
    return (1 - d) ** years


def main():
    for years in (25, 30):
        print(f"Over {years} years:")
        for name, d in RATES.items():
            print(f"  {name:30s} {d * 100:4.2f} %/yr: energy {lifetime_energy_share(d, years) * 100:5.1f} %, "
                  f"end power {end_power(d, years) * 100:5.1f} %")
    for name, d in RATES.items():
        if d > RATES["legacy 'UV'"]:
            print(f"  legacy gives {(lifetime_energy_share(0.0035, 25) / lifetime_energy_share(d, 25) - 1) * 100:4.1f} % "
                  f"more 25-year energy than {name}")

    print("\nChecks:")
    print(f"  no degradation keeps all energy: {lifetime_energy_share(0.0, 25):.12f}")
    d = 0.005
    closed = (1 - (1 - d) ** 25) / (d * 25)
    print(f"  sum equals the geometric closed form: {lifetime_energy_share(d, 25):.12f} vs {closed:.12f}")


if __name__ == "__main__":
    main()
