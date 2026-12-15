"""Can city waste be turned into electricity at 68 %? (topic 0.39, 2026-12-15)

Question (one sentence): with the steam temperatures that chlorine corrosion allows in waste-fired boilers, what
is the Carnot ceiling on electrical efficiency, how does the field's measured 20-30 % compare, and what would
68 % require?

Physics in words, before the numbers:
- Burning waste turns its chemical energy into heat; a steam cycle turns part of that heat into work. The share
  is capped by Carnot, 1 - T_cold / T_hot, where T_hot is the steam temperature, not the flame.
- Waste is rich in chlorine and alkali metals. Above about 370-400 degC steam, superheaters corrode in months
  (search results), so waste boilers run cooler steam than coal plants (about 540-600 degC [recall]).
- Real steam cycles reach roughly half to two thirds of Carnot [recall]; the field reports 20-24 % typical,
  22-28 % good, and just above 30 % for the best stand-alone plant (Amsterdam AEB).
- 68 % could only be a total including useful heat (combined heat and power), not electricity.
- Expected (AI guess, before the run): Carnot about 53-55 % at 400 degC steam, so 68 % electrical breaks the
  second law outright; the measured 22-28 % is about half of Carnot; combined heat and power totals of 80 %+
  are possible, so the legacy figure only makes sense as total energy use.

Values [recall]: condenser 30-45 degC; coal steam 600 degC. Nearest field model: Carnot and Rankine efficiency
with waste-specific corrosion limits. Not UET-distinct. The 68 % figure is LEGACY_UNREVIEWED.
"""
K = 273.15


def carnot(t_hot_c, t_cold_c):
    return 1 - (t_cold_c + K) / (t_hot_c + K)


def hot_needed(eta, t_cold_c):
    return (t_cold_c + K) / (1 - eta) - K


def main():
    print("Carnot ceiling for the steam cycle:")
    for th in (370.0, 400.0, 450.0, 600.0):
        lo, hi = carnot(th, 45.0), carnot(th, 30.0)
        print(f"  steam {th:5.0f} degC: {lo * 100:5.1f} - {hi * 100:5.1f} %")
    print("\nMeasured net electrical efficiency (search) as a share of Carnot at 400 degC (condenser 30-45 degC):")
    for name, e in (("typical", 0.22), ("good", 0.28), ("best stand-alone", 0.31)):
        print(f"  {name:18s} {e * 100:4.0f} %: {e / carnot(400.0, 30.0) * 100:4.0f} - {e / carnot(400.0, 45.0) * 100:4.0f} % of Carnot")
    print("\nWhat 68 % electrical would need:")
    print(f"  steam above {hot_needed(0.68, 30.0):.0f} degC even at the Carnot limit (condenser 30 degC)")
    print(f"  at 55 % of Carnot, a Carnot value of {0.68 / 0.55 * 100:.0f} %, which is impossible")

    print("\nChecks:")
    print(f"  Carnot at equal temperatures: {carnot(400.0, 400.0):.12f}")
    print(f"  inverse returns the efficiency: {carnot(hot_needed(0.68, 30.0), 30.0):.12f}")


if __name__ == "__main__":
    main()
