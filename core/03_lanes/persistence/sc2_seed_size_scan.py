"""Wave SC2 scan: threshold against seed size at fixed beta, and the seed size that gives 10 (uet_seed_size)."""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_seed_size as ss  # noqa: E402
import uet_spherical_compression as sc  # noqa: E402

OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/sc2_seed_size_2026-12-07.json"
SIZES = [0.01, 0.03, 0.1, 0.2, 0.3, 0.5, 1.0]
VARIANTS = {"base_beta1": {"beta": 1.0}, "beta0.3": {"beta": 0.3}, "beta3": {"beta": 3.0},
            "beta1_no_drag": {"beta": 1.0, "c": 0.0}, "beta1_q0.5": {"beta": 1.0, "q": 0.5}}


def _r(x):
    return None if x is None else round(x, 4)


def main() -> dict:
    out = {}
    for name, kw in VARIANTS.items():
        beta = kw.pop("beta")
        curve = {str(a): _r(sc.critical_ratio(beta, a0=a, n_iter=22, **kw)) for a in SIZES}
        try:
            a10 = ss.seed_size_for_ratio(10.0, beta, **kw)
        except ValueError:
            a10 = None
        cloud = ss.condensed_state(9.0, beta, a0=a10, **kw) if a10 else None
        out[name] = {"beta": beta, "other": kw, "R_crit_vs_a0": curve, "a0_for_R10": _r(a10), "cloud_at_R0_9": cloud}
        print(name, out[name], flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    main()
