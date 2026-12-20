from pathlib import Path
import os
out=Path(os.environ['AGENT_WORKSPACE'])
text='''# Harris County hospital-record intensity and scale sensitivity

## Deliverables

- `harris_hospital_intensity.gpkg`: projected GeoPackage in **NAD83 / UTM zone 15N (EPSG:32615)**.
  - `intensity_grid`: 1 km square cells with `kde_5km` and `kde_20km` Gaussian-kernel intensity estimates (recorded hospitals per km²).
  - `study_area`: Harris County plus a 50 km outward buffer.
  - `harris_county`: source Harris County boundary.
  - `hospitals_in_study_area`: 149 recorded locations within the study area, with selected source attributes.
- `scale_sensitivity.csv`: comparable summary statistics and cross-scale agreement measures.

## Method

The inputs were `hospitals.csv` and `counties.geojson`. Harris County was selected from the county layer by GEOID `48201`. Its projected boundary was buffered outward by 50,000 m to define the mapped area (about 27,548 km²; county alone about 4,668 km²). The buffer, rather than a set of county boundaries, provides a continuous, reproducible neighborhood around Harris County.

All hospital records with valid non-null latitude/longitude in geographic ranges were treated as point observations. Records were not filtered by status, hospital type, or beds, and each source row was counted once (the input hospital IDs are unique). Consequently, closed facilities remain included: the output maps **recorded locations**, not verified currently operating hospitals or capacity. No population or demand adjustment was made.

A planar Gaussian kernel density estimate was calculated on a 1 km grid in EPSG:32615. The two scales are Gaussian standard deviations (σ) of **5 km** and **20 km**, respectively—not circular search radii. The Gaussian was normalized to unit mass, so the resulting estimate is in hospital records per square kilometre. Grid counts were smoothed with a normalized Gaussian filter; only cells whose centers fall within the study-area polygon are written. For the calculation, valid input points within 80 km of the study boundary were used (four times the larger σ, where Gaussian contribution is negligible); this margin reduces artificial edge effects. The output grid cells are whole 1 km squares, so cells at the irregular study boundary can extend slightly beyond it.

## Reading `scale_sensitivity.csv`

Rows report mean, median, maximum and 90th-percentile threshold intensity; approximate integrated intensity (sum of cell estimates × 1 km²); and the fraction of that integral in cells at or above the scale-specific 90th percentile. Comparison rows report Pearson and Spearman correlations across the same in-area cells, the overlap of the two scale-specific top-decile sets as a fraction of the 5 km top decile, and the ratio of the two peak values. Integrated totals are approximate and need not equal the number of locations inside the area: kernel mass can fall outside the study boundary, and raster discretization and finite kernel support also affect the total.

In this run, the 5 km and 20 km surfaces have Pearson correlation **0.722** and Spearman correlation **0.617**; about **64.8%** of the 5 km top-decile cells also occur in the 20 km top decile. The 5 km peak is about **6.0×** the 20 km peak. Thus the broad placement of concentration is related across scales, but peak intensity and fine-scale hotspot ranking are sensitive to scale; the 20 km estimate is smoother and spreads intensity across a wider area.

## Limitations

These are descriptive kernel-smoothed counts from the supplied records, not a complete census or a measure of access, quality, beds, or utilization. Positional accuracy and source completeness are not independently verified. The two bandwidths are analytical choices; conclusions about localized peaks should be interpreted with the scale comparison in mind.
'''
(out/'methods.md').write_text(text)
print((out/'methods.md').stat().st_size, sorted(p.name for p in out.iterdir() if p.is_file() and p.name in ['harris_hospital_intensity.gpkg','scale_sensitivity.csv','methods.md']))