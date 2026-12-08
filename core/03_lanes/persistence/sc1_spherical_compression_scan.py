"""Wave SC1 applied: threshold t_cool/t_ff for each compression cutoff beta, and the beta that gives 10.

Uses core/03_lanes/persistence/uet_spherical_compression.py. Base case and one-at-a-time variants of the AI choices
(potential slope q, blob size a0, end radius, end time, initial contrast). No data. Writes
topics/0.2_Black_Hole_Physics/Result/sc1_spherical_compression_2026-12-07.json.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import uet_spherical_compression as sc  # noqa: E402

OUT = ROOT / "topics/0.2_Black_Hole_Physics/Result/sc1_spherical_compression_2026-12-07.json"
BETAS = [sc.BETA_SS15, 0.1, 0.3, 1.0, 3.0]
VARIANTS = {"base": {}, "q=0.5": {"q": 0.5}, "a0=1e-3": {"a0": 1e-3}, "a0=2e-2": {"a0": 2e-2},
            "r_end=0.025": {"r_end": 0.025}, "r_end=0.1": {"r_end": 0.1}, "t_end=200": {"t_end": 200.0},
            "delta0=1e-3": {"delta0": 1e-3}}


def main() -> dict:
    out = {"plane_parallel_rcrit": sc.critical_ratio(0.0, sph=0.0), "linear_rate_R10": sc.linear_rate(10.0),
           "variants": {}}
    for name, kw in VARIANTS.items():
        row = {str(b): sc.critical_ratio(b, **kw) for b in BETAS}
        out["variants"][name] = {"rcrit": row, "beta_for_10": sc.beta_for_ratio(10.0, **kw)}
        print(name, out["variants"][name], flush=True)
    OUT.write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8", newline="\n")
    return out


if __name__ == "__main__":
    main()
