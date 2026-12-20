import os,pathlib,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
report='''# DFW recorded hospital locations — map audit

## Purpose and scope

This is a descriptive map of the **178 records** selected from the supplied `hospitals.csv` for Texas's 11-county Dallas–Fort Worth–Arlington metropolitan scope: Collin, Dallas, Denton, Ellis, Hunt, Johnson, Kaufman, Parker, Rockwall, Tarrant and Wise. The scope is explicitly bounded to these counties; no date or observation period is supplied, so no temporal filter was applied. The unit is one CSV row / `hospital_id`, i.e. a recorded facility location, not a patient, visit, service area or event.

Selection used `state == TX` and the source `county` field matching the 11 counties. A point-in-polygon check against the provided county GeoJSON found all 178 selected points inside one of the 11 target polygons; checking all Texas rows also found no additional point-in-scope whose county field was outside the list. The listed counties therefore cover this supplied point inventory under both selection checks.

## Inputs and preparation

- `hospitals.csv`: 1,703 rows, 14 fields; includes ID, name, state/county, latitude/longitude, facility type, status and source URL. The target subset has 178 unique IDs and 178 unique coordinate pairs; no rows were removed or deduplicated. All target coordinates are non-null, finite and within valid longitude/latitude ranges. Coordinates are interpreted explicitly as x=longitude, y=latitude in EPSG:4326.
- `counties.geojson`: provided U.S. county boundaries. The 11 target polygons have valid, non-empty geometry and were read in EPSG:4326. Input data do not supply version/date metadata.
- The CSV's source field is populated for all selected rows: 167 entries point to a Texas DSHS facility/licensee page, 10 to another Texas DSHS hospital page, and 1 to a VA directory page. Those references and the underlying facility status/geocoding were not independently verified (offline inputs only).
- For display and scale-bar measurement, geometries were transformed with `to_crs` to UTM zone 14N (EPSG:32614; metres), suitable for this compact north-Texas extent. County and point data were transformed consistently. This is a display projection, not a claim about geocoding precision.

## Data checks and spatial assignment

All 178 selected coordinates lie inside the target-county geometry, but **3 CSV county values disagree with the county containing the supplied coordinate**:

| hospital_id | CSV county | Coordinate-in-polygon county |
|---:|---|---|
| 44275080 | Dallas | Collin |
| 53476262 | Denton | Tarrant |
| 9675010 | Dallas | Denton |

No records were moved or discarded. The final map's county totals use the point-in-polygon county, not the potentially inconsistent CSV county. Counts sum to 178:

| County | Records | County | Records |
|---|---:|---|---:|
| Collin | 29 | Dallas | 58 |
| Denton | 18 | Ellis | 3 |
| Hunt | 3 | Johnson | 1 |
| Kaufman | 3 | Parker | 2 |
| Rockwall | 3 | Tarrant | 55 |
| Wise | 3 | **Total** | **178** |

There are 163 `OPEN` and 15 `CLOSED` records; both statuses are retained. The input's facility-type field spans seven categories (including general acute care, long-term care, psychiatric, rehabilitation, special, children's and military). This map includes all 178 source records, rather than silently filtering by facility type. Confirm the intended facility definition before using it as an inventory of acute-care hospitals.

## Initial map versus improved map

- **Initial** (`dfw_initial_map.png`, shown in `map_comparison.png`): one uniform semi-transparent red point symbol on county outlines. It establishes the broad locations, but cannot distinguish open from closed records, has no county counts or status legend, and can be hard to read where marks cluster.
- **Improved final** (`dfw_hospitals_map.png`): keeps the same records, study extent and county outlines; uses blue circles for `OPEN` and red X symbols for `CLOSED`; adds a status legend, county labels with spatially assigned record totals, north arrow and 20-mile scale bar. Label positions were selected in relatively sparse parts of each county to improve legibility. The palette and point marks distinguish status without implying magnitude.
- `map_comparison.png` presents both maps side-by-side at the same geographic extent. Visual inspection found the improved version's labels and legend legible and the boundary/point alignment plausible. The central urban clusters remain visually dense; at the final map size the points can still overlap in those areas, and labels necessarily occupy map space. Both versions are descriptive location maps, not density surfaces.

The spatial record counts show that 160/178 records (89.9%) fall in Dallas, Tarrant, Collin and Denton counties. This is a concentration of **records in the supplied inventory**, not an estimate of hospital access, population coverage, service capacity or risk.

## Geographic interpretation and limitations

Observed points are concentrated in the core counties, with fewer records in the outer counties. Urban population/facility distribution is one plausible explanation, but reporting coverage, inclusion criteria, geocoding practice, facility type and data vintage are competing explanations that cannot be tested with the supplied files. The map does not establish that fewer records mean fewer services or absence of care. Some nearby points may overlap visually; coordinates are unique at the stored precision, but positional accuracy is unknown. The map uses county boundaries as context and county polygons only for count assignment; it does not infer county rates.

There is no population, person-time, demand, bed-capacity, travel-network, observation-effort or compatible service-area denominator. Therefore no access/risk/incidence comparison, statistically significant hotspot, causal claim or facility-coverage conclusion is justified. Status validity and reference date are unknown. For decision use, validate the three county mismatches, the location accuracy, source refresh date and the intended hospital/facility type; obtain an appropriate denominator and network/context layers if access or adequacy is the question.

## Validation / reproducibility summary

- Filter result: 178 in-scope records; unique IDs=178; duplicate coordinate pairs=0; missing/invalid target coordinates=0.
- Boundary check: 11 valid target county polygons; all 178 points spatially contained within a target county; three county-attribute disagreements documented; no target-in-county points omitted by the CSV county filter.
- Count check: spatially assigned county totals sum to 178; status totals sum to 178.
- CRS: source coordinates and boundaries EPSG:4326; final mapping reprojection EPSG:32614; no planar distance/KDE/rate analysis performed.
- Render check: final and comparison PNGs were reopened and visually inspected. Final: 2427×2090 px; comparison: 2720×1645 px. Comparison maintains the same geographic scope and marks as the two constituent maps.
- No smoothing, kernel bandwidth, grid or statistical test was used: individual recorded locations are the requested quantity, and a point map avoids presenting arbitrary smoothing as a unique hotspot pattern.

## Deliverables

- `dfw_hospitals_map.png` — improved final map.
- `map_comparison.png` — initial versus improved presentation.
- `map_audit.md` — this audit.
- `dfw_initial_map.png` — the initial panel image used for comparison.
'''
(ws/'map_audit.md').write_text(report)
# update compact task record
p=ws/'skill_task_state.json'; rec=json.loads(p.read_text())
rec['method']='Filter all Texas CSV records by 11-county source-county field; validate against target county polygons and ensure no omitted records based on location. Retain all records and statuses; project coordinates/boundaries to EPSG:32614 for plotting; compare simple uniform points with status-encoded point map and county totals derived by point-in-polygon. No KDE or rate analysis.'
rec['verified_evidence'].update({'target_records_within_metro_polygons':178,'additional_tx_records_in_scope_but_source_county_outside_scope':0,'point_in_polygon_counties':{'Collin':29,'Dallas':58,'Denton':18,'Ellis':3,'Hunt':3,'Johnson':1,'Kaufman':3,'Parker':2,'Rockwall':3,'Tarrant':55,'Wise':3},'county_field_mismatches':[{'hospital_id':44275080,'field_county':'Dallas','spatial_county':'Collin'},{'hospital_id':53476262,'field_county':'Denton','spatial_county':'Tarrant'},{'hospital_id':9675010,'field_county':'Dallas','spatial_county':'Denton'}],'facilities_type_count':7,'source_field_counts':{'TX DSHS facility licensee page':167,'TX DSHS hospital page':10,'VA directory':1},'final_png_dimensions_px':{'dfw_hospitals_map.png':[2427,2090],'map_comparison.png':[2720,1645]}})
rec['artifacts']=['dfw_hospitals_map.png','map_comparison.png','map_audit.md','dfw_initial_map.png']
rec['completed_operations'] += ['Produced initial and improved status-coded maps','Added county point-in-polygon counts and documented three county-field mismatches','Reopened and visually inspected final and comparison PNGs','Wrote audit and checked counts, dimensions and final artifacts']
rec['unresolved_assumptions'] += ['All input facility categories are retained; users requiring only acute-care hospitals should filter explicitly after confirming category scope.','Hospital facility source freshness and coordinate accuracy are unknown; the provided source URLs were not independently checked.']
rec['validation_gates']={'CRS_axis':'passed: explicit EPSG:4326 longitude/latitude and transformed to EPSG:32614 for display','count_and_duplicates':'passed: 178 target records; unique IDs and coordinates; all retained','boundary_consistency':'passed with exception documented: all points in target area; 3 county-field assignments disagree with point-in-polygon county','county_filter_completeness':'passed: no omitted TX points located in target polygons with source county outside target list','counts_status':'passed: spatial county totals and status totals sum to 178','render_inspection':'passed: final and comparison output reopened and visually inspected; labels, legend, scale/context readable','geographic_interpretation':'bounded: record concentration only; missing date/denominator/effort prevents access, risk, or coverage inference'}
rec['next_action']='Complete; deliver PNGs and audit.'
p.write_text(json.dumps(rec,indent=2))
print('audit bytes', (ws/'map_audit.md').stat().st_size, 'state bytes',p.stat().st_size)
