# Centre County planning maps — design note

## Coordinated design
Both 12 × 9 in landscape maps use the same county-focused extent, projected coordinates (NAD83 / Conus Albers, EPSG:5070), hierarchy, typography, legend rail, contextual neighboring tract outlines, scale bar, north arrow, and footer. Centre County tracts are emphasized; adjacent tracts are a quiet gray reference. Thin white internal boundaries and a dark county outline make tract units readable. Sequential warm colors indicate poverty prevalence; sequential teal-green colors indicate developed-land share. The maps are intended to be read together, not as a bivariate classification.

## Measures and classification
- **Estimated tract poverty:** `100 × below_poverty_est / poverty_universe_est`, using the supplied tract-level estimate table. The mapped classes are `<5`, `5–<10`, `10–<15`, `15–<25`, and `≥25` percent. A zero denominator is undefined and shown as hatched no-data, not as zero poverty.
- **Developed-land share:** `100 × developed pixels / valid land-cover pixels` within each tract. Land-cover codes 21, 22, 23, and 24 (developed open space through high-intensity developed) count as developed. Code 0 (background/no coverage) and code 11 (open water) are excluded from the denominator; other nonzero classes are included. The supplied raster is 30 m, EPSG:5070. A pixel is assigned to a tract when its center lies inside the tract; shares are pixel-count ratios, not area-weighted model estimates. Classes are `<10`, `10–<25`, `25–<50`, `50–<75`, and `≥75` percent.

## Inputs, assumptions, limitations
Inputs are `acs_pa.csv`, `tracts_pa.gpkg`, and `landcover_pa.tif` supplied for this task. GEOID joins select state 42 / county 027 and cover all 41 Centre County tracts. Poverty estimates are not accompanied by uncertainty intervals in the supplied table; the 20-person poverty universe in tract 121 makes its estimate especially unstable. Raster class definitions are treated as NLCD-style classes from their numeric codes; the TIFF metadata does not identify a source year. Consequently these are planning-screening maps, not current-condition guarantees, parcel-level measurements, or land-use suitability/zoning determinations. Temporal alignment and estimate uncertainty should be checked before consequential decisions.

## Deliverables
`centre_poverty_map.png`, `centre_developed_map.png` (200 dpi); `mapped_values.csv` (one row per tract with source counts, derived percentages, and land-cover pixel counts); this design note.
