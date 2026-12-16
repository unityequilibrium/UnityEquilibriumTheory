# Data Manifest: 0.28_Material_Synthesis

This document registers the source provenance and schema for empirical data used in 0.28_Material_Synthesis.

## Data Files
- **File:** `Data/05_Simulation/empirical_hydride_profile.json`
- **Source:** Synthetic Empirical R&D Baseline (Derived from literature constants)
- **Status:** Manifested & Auditable

## Correction (2026-12-15)
The entry above is kept as written, but its wording is not accurate:
- `Data/05_Simulation/empirical_hydride_profile.json` holds typed target values. They are not empirical and were not measured. Label: LEGACY_UNREVIEWED.
- `Data/Reference_Graphene_CVD.json` cites Li et al. 2009 (doi 10.1126/science.1171245) and Vlassiouk 2011 for CVD benchmarks, and `Data/03_Research/high_tc_hydrides.json` cites two DOIs for hydride lattices. Neither is in `docs/standard/data_manifest.json`, neither has a hash, and no wave uses them. Label: LEGACY_UNREVIEWED until checked against the cited papers.
- `Data/03_Research/Download_Superconductor_Lattice.py` is a download script. It was not run for these waves.

## Data status of the research waves
- No external data set was downloaded or hash-locked for the 2026-12 waves.
- The literature values they use came from search results and are cited in each note and in `Doc/FIELD_MAP.md`.
- Using real data would need the owner's permission to download, an entry in `docs/standard/data_manifest.json` and a sha256 lock.
