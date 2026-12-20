import os,pathlib,json,rasterio,collections
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
md='''# Fitness for joint elevation–land-cover use: Coconino County, Arizona

## Finding

The two supplied rasters’ **geometric grid footprints each cover 100%** of the Coconino County polygon. Their **valid-data overlap is not complete**: on the specified 30 m analysis grid, **53,678,910 of 53,686,665 AOI cell centers** have valid band-1 data in both rasters (**99.9856%**). That is approximately **48,311.019 km²** of grid-cell-equivalent area; **7,755 cells (about 6.9795 km² cell-equivalent)** are missing valid data in at least one input.

**Assessment:** spatial co-availability is near-complete at county scale, but not complete. This supports only a conditional spatial-coverage assessment—not an unconditional fitness-for-use approval. No acceptable coverage threshold or downstream use was specified, and coverage does not establish thematic accuracy, positional accuracy, elevation accuracy, or temporal comparability.

## Method and interpretation

- AOI: valid Coconino polygon (`GEOID=04005`) in `counties.geojson`, reprojected from EPSG:4326 to equal-area EPSG:5070. No geometry repair was needed. Projected polygon area is about **48,317.984 km²**.
- Analysis grid: the land-cover raster’s native **30 m EPSG:5070** grid alignment, extended to span the full county bounds (8,484 × 10,953 cells). The AOI denominator is the number of grid cells selected by the polygon **center rule** (`all_touched=False`): 53,686,665 cells, or 48,317.9985 km² on a 900 m²/cell basis. The small difference from the vector area reflects boundary pixelization.
- Land-cover validity: band 1 GDAL mask (`read_masks(1)>0`), honoring its declared nodata value 0. Elevation validity: band 1 sampled to the target grid with nearest-neighbor and its declared nodata value −9999 treated as invalid. Joint availability is the AND of those two masks inside the AOI. No data-value range, cloud, class-quality, or other product-specific exclusions were applied.
- Raster outer footprints geometrically intersect the full AOI for both inputs. That footprint result is distinct from the internal invalid-data gaps quantified below.

| Support measured | Valid AOI cells | AOI cell coverage | Cell-equivalent area |
|---|---:|---:|---:|
| Land cover alone | 53,679,359 | 99.9864% | 48,311.423 km² |
| Elevation alone | 53,679,438 | 99.9865% | 48,311.494 km² |
| **Both (joint)** | **53,678,910** | **99.9856%** | **48,311.019 km²** |

Joint gaps partition into 6,778 cells where both inputs are invalid, 528 where only land cover is invalid, and 449 where only elevation is invalid. Under 8-neighbor connectivity, these gaps form 235 components. The largest is 6,571 cells (about 5.914 km² cell-equivalent; 84.7% of all joint-gap cells), near the northern county edge (approximate center −111.8920°, 37.0017°). These are locations of invalid masks, not diagnoses of why the source data are invalid.

Boundary-policy sensitivity: using `all_touched=True` instead selected 53,707,624 AOI/boundary-touching cells, with 53,697,187 joint-valid cells (99.9806%). This includes cells touched by the county polygon even when their centers may be outside it. It is a sensitivity check, not the primary reported denominator or an exact area measurement.

## Fitness considerations and limits

1. **County-wide screening:** the joint-valid fraction is high, and the source footprints span the county. For analyses that tolerate small, explicitly masked gaps, the coverage result is encouraging. A decision that 99.9856% is sufficient must come from the user’s use case; no universal pass percentage is implied.
2. **Local or completeness-critical work:** do not treat the county as fully covered. Inspect the north-edge gap and the other invalid cells where they overlap the specific study locations, watersheds, habitats, or other critical geography. Exclude or separately resolve missing cells rather than silently filling them.
3. **Product suitability remains unverified:** inspected metadata does not provide acquisition dates, source lineage, a land-cover class legend/product QA, or elevation units/vertical datum. Therefore temporal matching and thematic/vertical fitness cannot be assessed from these inputs alone. The valid-mask definition is file-level nodata only.
4. **Resolution and resampling:** elevation is on a 1-arc-second EPSG:4269 grid, while land cover is on a 30 m EPSG:5070 grid. The elevation mask was nearest-neighbor sampled to 30 m target cell centers to assess co-availability; this does not prove every portion of each target cell has elevation support. The delivered file is a coverage mask, **not** a resampled elevation or land-cover dataset. For joint value analysis, use a documented resampling policy appropriate to continuous elevation versus categorical land cover, and carry the validity mask through that process.
5. **Area precision:** reported valid areas are equal-area 30 m cell-count equivalents using center-based AOI inclusion, not exact fractional intersections at the county boundary. No area weighting correction was necessary for the chosen equal-area grid, but edge-cell membership remains approximate.

## Delivered artifact

`joint_coverage.tif` is a tiled GeoTIFF on the 30 m EPSG:5070 grid. Values are: **1** = both band-1 masks valid inside Coconino; **0** = inside Coconino but at least one source invalid; **255 (NoData)** = outside the AOI. It is a spatial availability indicator only. Machine-readable definitions, inputs, grid, counts, area estimates, and validation notes are in `coconino_joint_coverage.json`.

## Decision

**Coverage-only conclusion:** near-complete spatial overlap, with small but real invalid-data gaps, including one dominant northern-edge gap. **Fitness for a particular joint analysis: conditional / not fully determined.** Confirm that these gaps are acceptable for the intended geography, and verify dates, class definitions, elevation units/datum, and product-specific quality before substantive interpretation. No pass/fail threshold was provided.
'''
(ws/'fitness_for_use.md').write_text(md)
# Update task record with verified outcomes and completed gates.
state=json.loads((ws/'skill_task_state.json').read_text())
state['verified_evidence']=[
 {'source':'counties.geojson','observation':'Selected GEOID 04005 Coconino Polygon; valid, EPSG:4326; transformed to EPSG:5070; no repair.'},
 {'source':'landcover_az.tif','observation':'Single-band uint8, EPSG:5070, 30 m grid, nodata 0, mask flags nodata, affine georeferencing; geometric footprint covers AOI.'},
 {'source':'elevation_az.tif','observation':'Single-band float32, EPSG:4269, 1 arc-second grid, nodata -9999, mask flags nodata, affine georeferencing; geometric footprint covers AOI.'},
 {'artifact':'coconino_joint_coverage.json','observation':'53,686,665 AOI center cells; landcover-valid 53,679,359; elevation-valid 53,679,438; joint-valid 53,678,910 (99.9855551%); 7,755 joint-gap cells; geometric footprint overlap 100% for each source.'},
 {'artifact':'joint_coverage.tif','observation':'Validated histogram: 1=53,678,910; 0=7,755; 255=39,238,587.'},
 {'artifact':'fitness_for_use.md','observation':'Conditional coverage-only fitness assessment with resolution, mask, temporal and product-metadata limitations.'}
]
state['completed_operations']=[
 'Inspected AOI, raster CRS/transforms/dimensions/nodata/mask flags and metadata.',
 'Projected AOI to EPSG:5070; measured geometric raster-footprint intersections.',
 'Built joint coverage mask on land-cover-aligned 30 m EPSG:5070 grid using full-AOI denominator and center rule; elevation mask nearest-neighbor sampled with nodata preserved.',
 'Counted per-source and joint valid cells, invalid partition, footprint area, and gap components; evaluated all-touched boundary sensitivity.',
 'Validated output histogram, denominator reconciliation, and mask polarity with a hand-checkable toy case.',
 'Wrote JSON, GeoTIFF, fitness report and task record.'
]
state['unresolved_assumptions']=[
 'Raster product dates/lineage, land-cover class legend and product QA, elevation units and vertical datum are absent from inspected metadata.',
 'Nearest-neighbor elevation mask sampling represents target-cell-center support and does not guarantee full-cell support.',
 'Center pixel inclusion and 30 m cell-equivalent areas approximate AOI area near the county boundary.',
 'No user-specified downstream use or acceptable coverage threshold; no pass/fail acceptance decision is made.'
]
state['validation_gates']=[
 'PASS: AOI geometry validity/CRS and raster georeferencing/masks inspected.',
 'PASS: complete AOI denominator used; both raster outer footprints geometrically cover AOI.',
 'PASS: band-1 validity rules explicit; joint validity calculated on a defined common grid.',
 'PASS: joint counts reconcile (53,678,910 + 7,755 = 53,686,665); output class counts and total reconcile.',
 'PASS: center/all-touched sensitivity and toy mask-polarity check performed.',
 'CONDITIONAL: no pass/fail threshold or application-specific validation supplied; source semantic and temporal fitness unresolved.'
]
state['next_action']='Deliver artifacts; downstream user should assess the identified gap against study geography and verify source dates, QA, land-cover legend, and elevation units/datum.'
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
# Validate JSON and output raster metadata/histogram.
data=json.loads((ws/'coconino_joint_coverage.json').read_text())
with rasterio.open(ws/'joint_coverage.tif') as s:
 print('raster',s.crs,s.width,s.height,s.nodata,s.descriptions,s.tags(1))
 print('expected grid area',8484*10953)
print('json joint %',data['results']['valid_data_coverage']['joint']['coverage_percent'])
for f in ['coconino_joint_coverage.json','joint_coverage.tif','fitness_for_use.md','skill_task_state.json']:
 print(f,(ws/f).stat().st_size)
