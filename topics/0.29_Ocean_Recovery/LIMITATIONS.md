# Physical & Engineering Limitations: 0.29_Ocean_Recovery

This document outlines the known boundaries, physical assumptions, and experimental limitations of Ocean Thermal Recovery & Bio-Structure Support.

## 1. Physical Boundaries & Edge Cases
- **Key Limitations:** Deep-sea pressure limitations, localized ecological disturbance bounds
- **Model Scope:** Current models reflect early-stage exploratory simulations. They do not constitute peer-reviewed external lab validations.

## 2. Claim Restraint
- Do not upgrade model fits or theoretical simulations into production-ready claims.
- All metrics are subject to empirical lab validation before commercial or engineering scaling.

## 3. Limits of the 2026-12-13 to 2026-12-15 waves
Added 2026-12-15. Sections 1-2 above are the earlier template and are kept as they were.
- **Scope.** Every wave is an energy, heat or mass budget built on the field's own models (see `Doc/FIELD_MAP.md`). None uses a UET equation, and none registers a claim. The results bound what is possible; they are not measurements.
- **Recalled values.** Many inputs are [recall] and unverified: seawater properties, absorbed sunlight, air-sea heat exchange, latent heat flux, heat-transfer coefficients, conductivities and pressure drops. Each script lists its own.
- **AI choices.** Flow path length, sampled depth, barrier width and some efficiencies were chosen by the AI. Each note says which.
- **Sources.** Literature values came from search results. The papers were not read in full.
- **Cooling.** Box models with one residence time; no reef-scale measurement of wind or humidity under a mesh; shading tested against light only at 2 m depth, not over weeks, and not by species.
- **Blue energy.** An ideal cell pair with no fouling, concentration polarisation or spacer losses beyond the slit model; the ceiling is an upper bound.
- **Microplastics.** Patch and river loads come from single studies (Lebreton 2018; Meijer 2021); boom retention is capped by item type, with item mass shares unknown.
- **Data.** No external data set was downloaded or hash-locked for these waves (see `Data/DATA_MANIFEST.md`).
