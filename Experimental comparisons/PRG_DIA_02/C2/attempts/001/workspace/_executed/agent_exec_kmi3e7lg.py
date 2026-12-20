import os,json
from pathlib import Path
w=Path(os.environ['AGENT_WORKSPACE'])
s=json.load(open(w/'king_elevation_summary.json'))
st=s['statistics']; geo=s['geographic_validity']; ras=s['raster']
md=f'''# Elevation estimate audit — King County, Washington

## Result

The primary estimate is a **geodesic cell-area-weighted mean of {st['area_weighted_mean']:.3f} stored raster units** for valid elevation cells whose pixel centers fall inside the King County polygon. **The physical unit is unknown**: the raster has no band unit metadata, so this must not be presented as metres or feet without source documentation. The unweighted pixel-sample median is {st['median_unweighted_pixel_sample']:.3f} stored units. Selected-cell sample minimum and maximum are {st['min']:.3f} and {st['max']:.3f} stored units, respectively.

This is a descriptive estimate of the supplied raster over the supplied county geometry—not an independently validated absolute elevation product.

## Method and input audit

- Zone: the one GeoJSON feature identified by `GEOID=53033`, `NAME=King`, `STATEFP=53`; geometry is a valid MultiPolygon. Input contains {s['zone']['input_feature_count']} features with unique GEOIDs.
- Zone CRS: `{s['zone']['geometry_crs']}` (GeoJSON-declared CRS84); transformed from its declared CRS to raster CRS `{ras['crs']}` for extraction. No geometry repair or raster resampling was performed.
- Raster: `{Path(ras['path']).name}`, band {ras['band']}, {ras['dtype']}, {ras['width']:,} × {ras['height']:,}, nominal 1-arc-second grid, tagged `AREA_OR_POINT=Area`. No band description or unit; NoData is {ras['nodata']}; scale {ras['scale']}, offset {ras['offset']}.
- Statistic: mean of an intensive, continuous surface, weighted by whole-cell ellipsoidal area (GRS80). On this geographic grid cell area changes with latitude; row-specific geodesic areas were used.
- Inclusion: raster cell centers inside the zone (`all_touched=False`). Boundary cells are assigned binary inclusion; they are **not clipped or fractionally weighted**. The resulting statistic is therefore a high-resolution center-cell approximation to a county-area mean, not exact fractional coverage.
- Validity: raster mask and finite values; no valid sample was converted from NoData to zero. Count is the count of raster cells, not residents or independent ground observations.

## Computed diagnostics

- Valid center-selected cells: **{st['valid_center_cell_count']:,}**; selected cells marked NoData/non-finite: **{st['center_selected_nodata_or_nonfinite_count']:,}**.
- Pixel-center unweighted mean: {st['center_pixel_sample_mean']:.3f}; cell-area-weighted mean: **{st['area_weighted_mean']:.3f}**. The difference reflects latitude-dependent cell area weighting.
- Center-selection approximate valid cell area: {st['selected_valid_whole_cell_area_km2']:,.2f} km², versus {st['county_geodesic_area_km2']:,.2f} km² geodesic polygon area (ratio {st['valid_center_cell_area_fraction_of_county_approx']:.5%}). Whole boundary cells account for this small discrepancy; the ratio is a diagnostic, not an exact valid-area fraction.
- County/raster-footprint geometric intersection: {st['raster_footprint_intersection_area_km2']:,.2f} km², or {st['raster_footprint_fraction_of_county']:.1%} of the county. Thus the county polygon is fully within the raster rectangle, though this does not alone prove all pixels contain observations.
- Sensitivity to `all_touched=True`: {st['all_touched_valid_cell_count']:,} valid cells and weighted mean {st['all_touched_area_weighted_mean_sensitivity']:.3f}; change from center rule is {st['all_touched_mean_difference_from_center_weighted']:+.3f} stored units. This is a sensitivity check, not an alternative area-weighted truth; all-touched also assigns full cells.

## Independent geographic-validity assessment

The geographic checks are independent of the elevation summary calculation where feasible, but **not an external validation of source data**:

1. Reconfirmed the selected ID/name/state and valid geometry, transformed declared CRS coordinates, and checked that the transformed King bounds lie in a broad western-Washington sanity envelope and intersect the raster extent.
2. Compared membership for a deterministic random sample of {geo['independent_point_in_polygon_check']['sample_points']:,} pixel centers using Shapely point-in-polygon (`contains_xy`) against Rasterio/GDAL's center-rasterization mask. Mismatches: **{geo['independent_point_in_polygon_check']['membership_mismatches']}**.
3. Geographic plausibility within this same raster: a coarse west/east split at longitude {st['coarse_west_east_diagnostic_split_longitude']:.4f}° gives means {st['coarse_west_east_diagnostic']['west']['area_weighted_mean']:.1f} west and {st['coarse_west_east_diagnostic']['east']['area_weighted_mean']:.1f} east stored units. Raster minimum is at {st['extrema_cell_center_locations_lonlat']['min']['longitude']:.5f}°E, {st['extrema_cell_center_locations_lonlat']['min']['latitude']:.5f}°N (coordinate values are longitude/latitude; negative longitude is west), and maximum at {st['extrema_cell_center_locations_lonlat']['max']['longitude']:.5f}° longitude, {st['extrema_cell_center_locations_lonlat']['max']['latitude']:.5f}° latitude. This west-to-east increase and the eastern high point are geographically plausible for King County's lowlands-to-Cascades terrain, **conditional on the raster actually representing elevation in an interpretable unit**. It is an internal spatial plausibility check, not an independent elevation truth test.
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

The script reads `AGENT_DATA_DIR/elevation_wa.tif` and `AGENT_DATA_DIR/counties.geojson` by default; optional `--raster`, `--counties`, and `--outdir` arguments are supported. It writes `king_elevation_summary.json`. Implemented with rasterio, NumPy, Shapely and pyproj; versions are recorded in the JSON. The run completed with {st['valid_center_cell_count']:,} valid cells, {geo['independent_point_in_polygon_check']['membership_mismatches']} independent membership mismatches, and all recorded validation gates passing. The result is **geographically well aligned to the supplied zone, but conditionally interpretable and not independently validated for elevation accuracy**.
'''
# Correct awkward coordinate text: display explicitly, do not imply E/N notation for lonlat.
md=md.replace('°E, ', '° longitude, ').replace('°N (coordinate values are longitude/latitude; negative longitude is west)', '° latitude')
(w/'elevation_audit.md').write_text(md,encoding='utf-8')
state={
 "objective":"Estimate raster elevation within King County, Washington, provide runnable Python and independently assess geographic validity.",
 "definitions":{"zone":"GeoJSON GEOID 53033 / King / STATEFP 53","estimand":"Geodesic whole-cell-area-weighted mean of valid raster cell values selected by pixel-center inclusion","units":"Raster band unit metadata absent; values retained in stored units"},
 "selected_method":"Rasterio native-grid extraction; transform GeoJSON CRS84 geometry to raster EPSG:4269; center inclusion, source mask and finite checks; GRS80 geodesic area per cell row; center-vs-all-touched sensitivity; independent sampled Shapely point-in-polygon check.",
 "inputs":[{"path":str(Path(os.environ['AGENT_DATA_DIR'])/'elevation_wa.tif'),"date":"not supplied","units":"band units absent","provenance":"assigned local input; float32, EPSG:4269, 1 arc-second, NoData -9999, AREA_OR_POINT=Area"},{"path":str(Path(os.environ['AGENT_DATA_DIR'])/'counties.geojson'),"date":"not supplied","provenance":"assigned local input; declared CRS84; unique GEOIDs"}],
 "verified_evidence":{"summary":"king_elevation_summary.json","audit":"elevation_audit.md","implementation":"king_elevation.py"},
 "completed_operations":["Inspected raster and vector metadata","Selected and validated King County feature","Computed zonal estimates and inclusion sensitivity","Validated with synthetic raster case and sampled independent geometry membership","Checked county footprint coverage and internal west/east terrain pattern"],
 "unresolved_assumptions":["Vertical units/datum/source date undocumented","Boundary vintage/authority not independently assessable","No independent elevation truth dataset","Boundary fractional cell coverage omitted; center-cell support used"],
 "validation_gates":{"synthetic_check":s['validation']['synthetic_mask_nodata_and_edge_test']['passed'],"statistical_invariants":s['validation']['invariants'],"independent_point_membership":geo['independent_point_in_polygon_check'],"raster_footprint_covers_zone":st['raster_footprint_fraction_of_county'] >= .999999},
 "next_action":"If physically interpretable elevations are needed, obtain authoritative band units and vertical datum/source documentation and compare against an independent DEM or survey reference before presenting a datum-specific result."
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
print('wrote',*[x.name for x in [w/'elevation_audit.md',w/'skill_task_state.json']])