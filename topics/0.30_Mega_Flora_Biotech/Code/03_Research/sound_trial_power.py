"""What experiment would settle whether sound helps plants grow? (topic 0.30, 2026-12-15)

Question (one sentence): how many plants per group would a controlled trial need to detect a sound effect on
growth of a given size, and what do the frequency-scanning designs common in the literature do to the chance
of a false positive?

Physics and statistics in words, before the numbers:
- The earlier wave showed sound cannot be the fuel; at most it is a signal. Whether that signal exists is now
  a question about experiments, not energy.
- Field status (search results): narrative reviews only, no pooled meta-analysis. Frequency, sound level and
  exposure are often not reported, which blocks one. Some large cited gains (2.4-3.1 times) come from a patent,
  not a controlled trial.
- Plants of one batch differ in size by a coefficient of variation of about 15-30 % [recall]. Detecting a mean
  difference delta needs n per group = 2 (z_alpha/2 + z_beta)^2 (CV / delta)^2 (two-sided t-test, normal
  approximation).
- A study that tries k frequencies and reports the best one has a chance 1 - 0.95^k of a false "effect" at
  p < 0.05 even with no real effect.
- Expected (AI guess, before the run): about 100 plants per group for a 10 % effect at CV 25 %, and only 3-4
  for the legacy +57.5 %. If the legacy effect were real, tiny studies would show it routinely, so its absence
  from any pooled synthesis argues it is much smaller. Ten frequencies give about a 40 % false-positive chance.

Nearest field model: standard two-sample power analysis and the family-wise error rate. Not UET-distinct.
The +57.5 % figure is LEGACY_UNREVIEWED.
"""
from statistics import NormalDist

Z = NormalDist().inv_cdf
ALPHA, POWER = 0.05, 0.80


def n_per_group(effect, cv, alpha=ALPHA, power=POWER):
    return 2 * (Z(1 - alpha / 2) + Z(power)) ** 2 * (cv / effect) ** 2


def family_false_positive(k, alpha=ALPHA):
    return 1 - (1 - alpha) ** k


def main():
    print("Plants per group for 80 % power at p < 0.05:")
    print("  effect    CV 15 %   CV 25 %   CV 30 %")
    for eff in (0.05, 0.10, 0.20, 0.575):
        row = "  ".join(f"{n_per_group(eff, cv):8.1f}" for cv in (0.15, 0.25, 0.30))
        print(f"  {eff * 100:5.1f} %  {row}")
    print("\nChance of at least one false 'effect' when k frequencies are tried and the best reported:")
    for k in (1, 3, 5, 10, 20):
        print(f"  k = {k:2d}: {family_false_positive(k) * 100:5.1f} %  (Bonferroni threshold p < {ALPHA / k:.4f})")
    n10 = n_per_group(0.10, 0.25, alpha=ALPHA / 10)
    print(f"\nA 10-frequency scan with Bonferroni, 10 % effect, CV 25 %: {n10:.0f} plants per group, "
          f"{n10 * 11:.0f} plants in all (10 arms + control)")

    print("\nChecks:")
    print(f"  n scales as 1/effect^2: {n_per_group(0.05, 0.25) / n_per_group(0.10, 0.25):.12f}")
    print(f"  z(0.975) = {Z(0.975):.6f} (textbook 1.959964)")
    print(f"  family rate at k = 1 equals alpha: {family_false_positive(1):.12f}")


if __name__ == "__main__":
    main()
