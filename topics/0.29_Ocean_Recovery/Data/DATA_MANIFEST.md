# Data Manifest: 0.29_Ocean_Recovery

This document registers the source provenance and schema for empirical data used in 0.29_Ocean_Recovery.

## Data Files
- **File:** `Data/05_Simulation/empirical_ocean_profile.json`
- **Source:** Synthetic Empirical R&D Baseline (Derived from literature constants)
- **Status:** Manifested & Auditable

## Correction (2026-12-15)
The entry above is kept as written, but its wording is not accurate:
- `Data/05_Simulation/empirical_ocean_profile.json` holds typed target values (dissipation 3.2 W/m^2, carbon ROI 1.8). They are not empirical and were not measured. Label: LEGACY_UNREVIEWED.
- `Data/NOAA_CRW_Global_Heat_Stress_2024.json` holds a short list of reef sites with a maximum temperature and a risk word. Its file name points to NOAA Coral Reef Watch, but no source URL, retrieval date or hash is recorded, and it is not in `docs/standard/data_manifest.json`. Its provenance is unknown. Label: LEGACY_UNREVIEWED. No wave uses it.

## Data status of the research waves
- No external data set was downloaded or hash-locked for the 2026-12-13 to 2026-12-15 waves.
- The literature values they use came from search results and are cited in each note and in `Doc/FIELD_MAP.md`.
- Using real data, for example NOAA Coral Reef Watch degree heating weeks for a named reef, would need the owner's permission to download, an entry in `docs/standard/data_manifest.json` and a sha256 lock.
