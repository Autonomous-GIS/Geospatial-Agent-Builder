import os
w=os.environ['AGENT_WORKSPACE']
text='''# Road–development sensitivity: methods and interpretation

## Result in brief

The comparison is **stable across the county, 10 km grid, and 2 km grid scales if “road–development relationship” means mapped road length per unit of developed land**. Coconino has about **93.07 km of mapped road per km² of developed land**, versus **15.23 km/km²** in Maricopa at county scale (Coconino/Maricopa = **6.11×**). At both grid scales, Coconino also has the larger median cell-level road/developed-area ratio (172.60 vs 65.08 at 10 km; 78.10 vs 24.76 at 2 km).

That is not the only possible comparison: **mapped-road density per total county land area ranks the counties the other way**—Maricopa is about 216.83 km/100 km², compared with 92.84 in Coconino. Maricopa also has much more developed land (14.23% vs 1.00%). Thus the ranking is stable for road length normalized by developed area, but the broader conclusion depends on the denominator. Within both counties, grid-cell road density is positively associated with developed-land share; the rank association is stronger in Maricopa at both resolutions.

## Inputs and geographic preparation

- `roads_az.gpkg` (layer `roads`): selected records with `county_geoid` 04013 (Maricopa) and 04005 (Coconino); all mapped road features were retained, without filtering on road class.
- `counties.geojson`: county outlines selected by GEOID and transformed to EPSG:5070.
- `landcover_az.tif`: 30 m raster, EPSG:5070, with 0 treated as NoData. Raster codes 21–24 were treated as developed classes (the standard NLCD developed-class coding); all other valid classes were treated as non-developed. The raster has no class legend/epoch in its metadata, so this class interpretation and date are not independently confirmed by the supplied metadata.

All lengths, areas, and grids are in the projected EPSG:5070 coordinate system (meters; equal-area). County land/developed areas are calculated from 30 m pixel centers falling inside each county; each included pixel contributes 0.0009 km². Therefore the reported county area is raster-covered area, not the Census area attribute.

## Scales and calculations

1. **County scale:** sum planar lengths of all selected road geometries assigned to each county; sum valid and developed raster pixels inside the county.
2. **10 km and 2 km local scales:** use square grids anchored at the EPSG:5070 coordinate origin (cell index is floor of coordinate / grid size). Raster pixel centers determine the valid/developed pixel counts per county cell. Every cell with at least one valid raster pixel is included, including cells with zero developed pixels.

The CSV fields are:

- `land_area_km2`, `developed_area_km2`, and `developed_share_pct`: valid raster area, developed area, and their ratio.
- `road_length_km`: county-scale exact projected feature length; for grids, length allocated to cells as described below and summed for the county.
- `road_density_km_per_100km2`: road length divided by valid land area, scaled to 100 km².
- `road_km_per_developed_km2`: road length divided by developed area. At county scale this uses the full county road length. At grid scales this uses the total grid-allocated road length divided by total developed area.
- `median_grid_road_km_per_developed_km2`: median of cell road length / cell developed area, among cells with any developed pixels; blank for county scale. This is an unweighted median, not an area-weighted mean.
- `spearman_rho_road_density_vs_dev_share`: Spearman rank correlation across all valid grid cells between cell road density (km per km² of valid raster area) and developed share. It is not calculated for a single county-wide observation.
- `grid_cells`, `developed_grid_cells`, `grid_size_m`, and `scale` identify the aggregation and support.

For grid allocation, road geometries were densified to segments no longer than 100 m; each segment's length was assigned to the grid cell containing its midpoint. This approximates boundary-crossing segment allocation at grid scale. Consequently, the summed grid lengths are slightly below the exact county total (by about 9 km in Maricopa and 16 km in Coconino at 2 km resolution; under 0.04%), primarily because segments can fall in cells without valid in-county raster pixels. County-scale lengths use the exact projected geometry lengths. This small discrepancy does not change the reported ranking.

## Interpretation and limitations

The normalized aggregate road/developed-area comparison and the median developed-cell comparison both put Coconino above Maricopa at each scale, supporting a stable ranking under these definitions. The local correlations are positive at both scales (Maricopa: 0.880 at 10 km and 0.794 at 2 km; Coconino: 0.693 and 0.500), indicating that cells with more developed land tend also to have greater mapped road density in rank terms. Correlation is descriptive and does not imply that roads caused development (or vice versa).

The county-level ratio can be high where developed area is sparse: it divides *all* mapped county roads—including roads in undeveloped areas—by developed area. It should not be read as roads physically located only in developed land. The all-land road-density metric answers a different question and reverses the county ranking. Grids are aligned to the projected coordinate origin, and the medians depend on resolution and the inclusion of cells with any developed pixels; they are sensitivity summaries, not independent observations. The analysis inherits completeness, positional accuracy, classification, and temporal limitations of the supplied data and does not establish causality.
'''
open(os.path.join(w,'methods.md'),'w').write(text)
print(os.path.getsize(os.path.join(w,'methods.md')),os.path.getsize(os.path.join(w,'road_development_sensitivity.csv')))
