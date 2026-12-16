# Data Manifest: 0.31_SpaceTime_Propulsion

This document registers the source provenance and schema for empirical data used in 0.31_SpaceTime_Propulsion.

## Data Files
- **File:** `Data/05_Simulation/empirical_transmedium_profile.json`
- **Source:** Synthetic Empirical R&D Baseline (Derived from literature constants)
- **Status:** Manifested & Auditable

## Correction (2026-12-15)
The entry above is kept as written, but its wording is not accurate:
- `Data/05_Simulation/empirical_transmedium_profile.json` holds typed target values. They are not empirical and were not measured. Label: LEGACY_UNREVIEWED.
- `Data/03_Research/plasma_natural_constants.json` says its values come from NIST CODATA 2018. It is not in `docs/standard/data_manifest.json` and no wave uses it.

## Data status of the research waves
- No external data set was downloaded or hash-locked for the 2026-12 waves.
- The literature values they use came from search results and are cited in each note and in `Doc/FIELD_MAP.md`.
- Using real data would need the owner's permission to download, an entry in `docs/standard/data_manifest.json` and a sha256 lock.
