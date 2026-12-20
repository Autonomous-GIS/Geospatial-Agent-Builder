# Florida county shape screening: assumptions and interpretation

## Purpose and scope

This is a **geographic-shape-only screening indicator** for possible service-delivery friction, not a measure or prediction of actual service access, cost, response time, or need. It compares the 67 Florida county polygons selected from the supplied `counties.geojson` by state FIPS `12`. The input has no documented vintage/scale metadata in the file, so no more specific source-date claim is made.

The screening assumes that, all else equal, a less compact, more indented, or more elongated county footprint could pose additional logistical challenges. That is only a hypothesis. County area, population distribution, road/ferry networks, bridges, travel time, water barriers, service locations, and cross-county service arrangements are not modeled. County shape alone cannot establish that delivery is difficult; do not use these ranks for funding, performance evaluation, or resource allocation without operational data and local validation.

## Processing and definitions

- Filter on `STATEFP == 12`; preserve one record per county GEOID (67 unique counties).
- Reproject polygon geometry from the input CRS (CRS84 longitude/latitude) to **EPSG:3086, NAD83 / Florida GDL Albers** before calculating planar area, perimeter, and lengths. The GeoPackage geometries are stored in EPSG:3086. The input geometries were valid and non-empty; no geometry repair was needed.
- Calculate four dimensionless shape-burden scores on the supplied, unsimplified geometry. For every metric, **larger score means more shape burden**, and metric rank 1 is the highest score / screening extreme:
  1. `perimeter_compactness` = perimeter² / (4π × area); 1 is circular, higher values indicate more perimeter relative to area.
  2. `convex_hull_ratio` = convex-hull area / county area; 1 is convex, higher values indicate more indentation/concavity.
  3. `elongation_ratio` = long / short side of the minimum-area rotated bounding rectangle; higher indicates greater elongation.
  4. `inverse_reock` = area of the minimum enclosing circle / county area; larger indicates a less circle-filling shape.
- Polygon area and boundary length include multipart components and any interior rings as represented in the source. Scores are shape descriptors, not normalized by county size or population.
- `median_metric_rank` is the median of the four metric ranks, used as a transparent consensus summary rather than a combined physical score. `screening_rank` orders counties by this median (1 = most shape-burdened); tied median ranks share the minimum rank. Metric ranks use average ranks for ties. The table also retains each component rank, raw score, rank range, population standard deviation of the four ranks (`metric_rank_sd`), and count of measures in the top 17 (top quartile) (`top_quartile_metric_count`).
- Boundary representation sensitivity is checked by recalculating perimeter compactness after topology-preserving simplification at 250 m and 1,000 m in EPSG:3086. These are diagnostic alternatives only; the main metric ranks and consensus use the original input geometry. `perimeter_simplification_rank_range` is the rank span across original, 250 m, and 1,000 m variants.

## Stability and interpretation

The four metrics do **not** yield one uniformly stable county ordering. Pairwise Spearman rank correlations range from **-0.31 to 0.91** (mean 0.28). Perimeter compactness and convex-hull ratio align strongly (ρ = 0.91), while elongation is weakly or negatively associated with the other dimensions (ρ range -0.31 to -0.06). Across pairs of metrics, overlap of the top 17 counties is 3–16 counties. This indicates distinct geometric phenomena, not merely noise; the median rank is a convenient summary but can conceal disagreement.

Perimeter compactness is highly stable to the two tested generalizations: rank Spearman ρ is **1.000** at 250 m and **0.997** at 1,000 m versus the original. The maximum individual rank shift is 5 places. This is only a limited scale-sensitivity check; it does not test other source vintages, boundary digitization, alternate projections, or coastline/island inclusion rules.

The leading consensus counties are Monroe, Franklin, Escambia, Pinellas, Lake. Read their positions alongside `metric_rank_range` and `top_quartile_metric_count`: wide rank ranges indicate metric-dependent classifications. For example, the overall ranking deliberately does not label a county “difficult” solely because it is large or geographically remote. At the low end, counties can simply have relatively compact shapes by these metrics, not necessarily easy service delivery.

## Output files

- `county_shape_sensitivity.csv`: one row per Florida county, ordered by consensus screening rank; raw metrics, component ranks, simplified-perimeter sensitivity, and consensus diagnostics.
- `screening.gpkg`: `florida_counties` layer, projected polygons with the same attributes for mapping and GIS review.
