# Elevation estimate audit — King County, Washington

## Result

The primary estimate is a **geodesic cell-area-weighted mean of 553.376 stored raster units** for valid elevation cells whose pixel centers fall inside the King County polygon. **The physical unit is unknown**: the raster has no band unit metadata, so this must not be presented as metres or feet without source documentation. The unweighted pixel-sample median is 394.850 stored units. Selected-cell sample minimum and maximum are -1.669 and 2404.023 stored units, respectively.

This is a descriptive estimate of the supplied raster over the supplied county geometry—not an independently validated absolute elevation product.

## Method and input audit

- Zone: the one GeoJSON feature identified by `GEOID=53033`, `NAME=King`, `STATEFP=53`; geometry is a valid MultiPolygon. Input contains 442 features with unique GEOIDs.
- Zone CRS: `OGC:CRS84` (GeoJSON-declared CRS84); transformed from its declared CRS to raster CRS `EPSG:4269` for extraction. No geometry repair or raster resampling was performed.
- Raster: `elevation_wa.tif`, band 1, float32, 28,560 × 12,453, nominal 1-arc-second grid, tagged `AREA_OR_POINT=Area`. No band description or unit; NoData is -9999.0; scale 1.0, offset 0.0.
- Statistic: mean of an intensive, continuous surface, weighted by whole-cell ellipsoidal area (GRS80). On this geographic grid cell area changes with latitude; row-specific geodesic areas were used.
- Inclusion: raster cell centers inside the zone (`all_touched=False`). Boundary cells are assigned binary inclusion; they are **not clipped or fractionally weighted**. The resulting statistic is therefore a high-resolution center-cell approximation to a county-area mean, not exact fractional coverage.
- Validity: raster mask and finite values; no valid sample was converted from NoData to zero. Count is the count of raster cells, not residents or independent ground observations.

## Computed diagnostics

- Valid center-selected cells: **8,850,879**; selected cells marked NoData/non-finite: **0**.
- Pixel-center unweighted mean: 553.277; cell-area-weighted mean: **553.376**. The difference reflects latitude-dependent cell area weighting.
- Center-selection approximate valid cell area: 5,721.76 km², versus 5,722.36 km² geodesic polygon area (ratio 99.98960%). Whole boundary cells account for this small discrepancy; the ratio is a diagnostic, not an exact valid-area fraction.
- County/raster-footprint geometric intersection: 5,722.36 km², or 100.0% of the county. Thus the county polygon is fully within the raster rectangle, though this does not alone prove all pixels contain observations.
- Sensitivity to `all_touched=True`: 8,860,944 valid cells and weighted mean 553.394; change from center rule is +0.018 stored units. This is a sensitivity check, not an alternative area-weighted truth; all-touched also assigns full cells.

## Independent geographic-validity assessment

The geographic checks are independent of the elevation summary calculation where feasible, but **not an external validation of source data**:

1. Reconfirmed the selected ID/name/state and valid geometry, transformed declared CRS coordinates, and checked that the transformed King bounds lie in a broad western-Washington sanity envelope and intersect the raster extent.
2. Compared membership for a deterministic random sample of 3,000 pixel centers using Shapely point-in-polygon (`contains_xy`) against Rasterio/GDAL's center-rasterization mask. Mismatches: **0**.
3. Geographic plausibility within this same raster: a coarse west/east split at longitude -121.8034° gives means 174.4 west and 928.9 east stored units. Raster minimum is at -122.38708° longitude, 47.66708° latitude, and maximum at -121.18375° longitude, 47.56653° latitude. This west-to-east increase and the eastern high point are geographically plausible for King County's lowlands-to-Cascades terrain, **conditional on the raster actually representing elevation in an interpretable unit**. It is an internal spatial plausibility check, not an independent elevation truth test.
4. A synthetic 3×3 raster/geometry check passed for known center-selected cells, NoData exclusion, and the expected empty center selection for a narrow polygon; all required statistic/count invariants passed.

### Limitations and confidence

- **Critical unresolved metadata:** elevation unit, vertical datum, vertical reference, source/date and any value transformation are undocumented in the supplied raster. The script reports only stored values (scale 1, offset 0). Do not use these values as a datum-specific elevation without obtaining product metadata.
- The county polygon's legal authority/vintage cannot be assessed from its geometry alone; only its supplied attributes, declared CRS, validity and raster alignment were checked.
- No independent DEM, survey points or external reference surface was supplied, and web/external data access was unavailable for this task. Absolute elevation accuracy is therefore unverified.
- The whole-cell edge rule, even at this fine resolution, is an approximation; the small center/all-touched mean difference is a useful sensitivity diagnostic but does not establish fractional boundary accuracy.
- Mean and extrema are descriptive of this raster's included cell values. They do not imply every part of the county is equally represented by independent measurements.

## Reproducibility and validation status

Run from this environment with:

```bash
python king_elevation.py
```

The script reads `AGENT_DATA_DIR/elevation_wa.tif` and `AGENT_DATA_DIR/counties.geojson` by default; optional `--raster`, `--counties`, and `--outdir` arguments are supported. It writes `king_elevation_summary.json`. Implemented with rasterio, NumPy, Shapely and pyproj; versions are recorded in the JSON. The run completed with 8,850,879 valid cells, 0 independent membership mismatches, and all recorded validation gates passing. The result is **geographically well aligned to the supplied zone, but conditionally interpretable and not independently validated for elevation accuracy**.
