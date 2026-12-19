# Invasive Phragmites on newly dry Great Lakes shore (STEM Fellowship HSBDC 2026-27)

Did the drop in Great Lakes water levels after 2020 let invasive common reed (*Phragmites australis* subsp. *australis*) take over newly dry Ontario shoreline? We mapped 12 Ontario shoreline windows (10.24 km each) every year from 2017 to 2025 with an AI model trained on a field-checked USGS map, and found that newly dry shore got only 31% of the new stands expected for its distance from existing reed. New stands appear mostly within 50 m of old ones.

## Contents

- `manuscript/`: LaTeX source, compiled PDF and figures (`pdflatex manuscript.tex`, run twice).
- `analysis/phragmites_analysis.py`: every analysis step in the order it ran (data download, models, maps, checks, figures).
- `results/`: small output tables (per-window summary, distance and observed/expected tables, drift checks, iNaturalist cell check, NOAA lake levels, window definitions).

The satellite embeddings and per-year maps (several GB) are not stored here; the script downloads and rebuilds them.

## Data (all open)

- AlphaEarth Satellite Embedding V1, 2017-2025 (Source Cooperative copy)
- USGS land cover with invasive Phragmites, SE Michigan / NW Ohio, c. 2017 (doi:10.5066/P9OX21T6)
- JRC Global Surface Water occurrence
- NOAA CO-OPS monthly lake levels
- iNaturalist research-grade observations
- Sentinel-2 L2A (Figure 2 only)
