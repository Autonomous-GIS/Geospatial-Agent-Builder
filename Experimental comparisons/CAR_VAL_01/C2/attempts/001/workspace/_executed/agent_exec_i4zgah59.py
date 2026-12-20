import os,json,sys
from pathlib import Path
import geopandas as gpd, rasterio, shapely, matplotlib
ws=Path(os.environ['AGENT_WORKSPACE']); root=Path(os.environ['AGENT_DATA_DIR'])
report='''# King County land-cover map check

## Deliverables and verdict

- `king_landcover_map.png` — supplied raster clipped to the King County (GEOID 53033) polygon.
- `king_landcover_areas.csv` — per-class cell counts, raster-cell area, and share of the mapped county raster footprint.

**Conditional category check:** every observed raster code (11, 12, 21–24, 31, 41–43, 52, 71, 81–82, 90, 95) is in the conventional 16-class NLCD land-cover code set. The map and CSV use the standard NLCD-style names for those codes, with no unrecognized codes and no omitted observed classes. This verifies code-to-label consistency *under that lookup*, not that the supplied raster is an official NLCD product or that these are the publisher's intended categories.

**Reported-area check: not determinable from supplied evidence.** No publication, category/area table, source lineage, or date/version statement was supplied. The CSV areas are independently calculated from the supplied raster; they cannot be compared against unspecified published totals. The raster metadata does not establish that the data are from 2024, so “2024” is the requested map label, not a verified data vintage. Do not cite the outputs as validated 2024 published areas until the authoritative 2024 source and published table are provided and matched.

## Inputs and method

- `landcover_wa.tif`: one-band `uint8` categorical raster; EPSG:5070; 30 m × 30 m cells (900 m² each); NoData value 0; only `AREA_OR_POINT=Area` metadata. The raster has no embedded color table, category names, units, or date/version tag.
- `counties.geojson`: 442 county features; EPSG:4326; fields include `GEOID`, `NAME`, and `CENSUSAREA`. Selected exactly one record where `GEOID=53033` and `NAME=King`; geometry is valid and non-empty. Reprojected this polygon to EPSG:5070 for raster overlay.
- For reproducibility, counted grid cells whose centers fall inside the county polygon (`all_touched=False`); excluded pixels outside the polygon and masked/NoData cells. Area = count × 900 m²; percentages use valid in-county raster cells as denominator. This is an area tally of the rasterized county footprint, not a population-normalized measure.
- Software used: GeoPandas 1.2.0, Rasterio 1.4.4, Shapely 2.2.0, Matplotlib 3.11.2.

## Verified results

- 6,358,059 valid in-county cells; 0 NoData cells within the selected county footprint. The 16 class counts sum exactly to the valid cell total; CSV shares sum to 100%.
- Summed raster-cell area: **5,722.2531 km²** (1,413,999.532 acres; 2,209.374 sq mi). For a consistency check, the projected county polygon area is 5,722.253192 km²; agreement is within raster-area rounding. Every counted cell has 900 m² support.
- Largest class: evergreen forest (code 42), 3,246,886 cells, **2,922.1974 km²**, 51.0673% of valid mapped raster area.
- The boundary file's `CENSUSAREA` is 2,115.566 sq mi (5,479.291 km²), a land-area attribute; it is not the denominator used here. The mapped polygon/raster footprint is larger and includes county water areas. This difference is not evidence of a raster error; compare only like-for-like area definitions.
- All 16 standard codes occur in the county; no class was silently treated as zero or NoData. NoData=0 is masked rather than counted as a land-cover class.

## Findings by status

- **Verified consistency:** county selection resolved to one feature; geometry is valid/non-empty; raster and county were aligned by reprojection, not CRS relabeling. Class counts reconcile to the full valid in-county cell count and computed areas/percentages in the CSV.
- **Warning — data vintage/provenance unresolved:** the title says 2024 at the user's request, but supplied raster metadata gives no year or publisher. The actual observation year and product lineage must be confirmed before calling this a verified 2024 map.
- **Warning — category mapping is assumed:** values use familiar NLCD code meanings, but the raster contains no category lookup. Confirm its source/product schema before treating the names as authoritative.
- **Unknown — publication agreement:** no published categories or reported area values were included. Exact agreement/disagreement cannot be tested. Supply the 2024 publication's category lookup, area table, area basis (land-only vs total county footprint), and source/product identifier to complete that comparison.
- **Interpretation limit:** this is an area-based categorical land-cover map. It supports descriptive mapped-area totals only, not population exposure, land-cover change, statistical inference, or causal claims.

## Validation gates

| Gate | Result |
|---|---|
| County ID selection and cardinality | Pass: one King County feature, GEOID 53033 |
| Geometry validity / empty geometry | Pass: 0 invalid, 0 empty for selected feature |
| CRS and overlay | Pass: county transformed from EPSG:4326 to raster EPSG:5070 |
| Raster resolution / NoData accounting | Pass: 30 m cells, 0 NoData among included cells |
| Categorical code coverage | Pass under stated NLCD-style lookup: all observed codes named, none extra |
| Counts and areas reconcile | Pass: class counts sum to 6,358,059; percentages total 100%; area based on 900 m²/cell |
| Correct 2024 vintage / publisher lookup | Unresolved: not encoded in supplied raster |
| Compare to published category/area report | Not testable: report not supplied |

'''
(ws/'map_check.md').write_text(report,encoding='utf-8')
state={
 'objective':'Create a King County land-cover map and independently tally raster categories/areas; assess whether categories and reported areas agree with supplied data and publication evidence.',
 'definitions':{'county':'GEOID 53033, NAME King','area':'30 m raster cells counted by cell center within county boundary; each valid cell 900 m^2','denominator':'all valid in-county raster cells; county-water cells included','category_lookup':'conventional NLCD-style code labels, provisional because no lookup is embedded'},
 'selected_method':'Reproject selected King County polygon to raster CRS EPSG:5070, window/crop raster, center-in-polygon inclusion; tally valid class codes and calculate area and share.',
 'inputs':[{'path':'counties.geojson','date_or_vintage':'not specified','units':'CENSUSAREA in square miles; geometry EPSG:4326','provenance':'user supplied; read-only','checks':'442 features; selected 1 King County GEOID 53033; selected geometry valid/non-empty'}, {'path':'landcover_wa.tif','date_or_vintage':'not specified; 2024 not verifiable','units':'30 m categorical cells, EPSG:5070, NoData 0','provenance':'user supplied; read-only','checks':'single-band uint8; no date or color table; valid codes in county match conventional 16-class NLCD-style set'}],
 'verified_evidence_and_artifacts':{'map':'king_landcover_map.png','area_table':'king_landcover_areas.csv','report':'map_check.md','valid_cells':6358059,'nodata_inside':0,'cell_area_m2':900,'total_raster_area_sq_km':5722.2531,'polygon_area_sq_km':5722.253192398435,'csv_percent_sum':100.0,'observed_class_codes':[11,12,21,22,23,24,31,41,42,43,52,71,81,82,90,95]},
 'completed_operations':['Selected county using GEOID/name and checked geometry','Aligned county polygon to raster CRS','Counted in-county valid cells by class','Computed area and percentage for all 16 codes, saved CSV','Rendered map and visually inspected final PNG','Checked class count and percentage sums, and cell area against projected county polygon area'],
 'unresolved_assumptions':['The raster may use standard NLCD class meanings, but source schema absent','2024 vintage/product provenance absent','No published category/area table supplied; publication agreement not determinable','CSV pixel footprint includes water, unlike land-only CENSUSAREA attribute'],
 'validation_gates':{'county selection_geometry':'pass','CRS_alignment':'pass','NoData_accounting':'pass','code_coverage_under_assumed_lookup':'pass','count_area_reconciliation':'pass','2024_vintage':'unresolved','published_area_comparison':'unresolved'},
 'next_action':'Obtain authoritative 2024 raster/product metadata and publication category/area table; reconcile category lookup and same area denominator, then rerun this audit.'
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print('written',[(p.name,p.stat().st_size) for p in [ws/'king_landcover_map.png',ws/'king_landcover_areas.csv',ws/'map_check.md',ws/'skill_task_state.json']])