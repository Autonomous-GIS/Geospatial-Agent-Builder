import pathlib, os, json, textwrap, pandas as pd, numpy as np
w=pathlib.Path(os.environ['AGENT_WORKSPACE']); w.mkdir(exist_ok=True)
audit=r'''# Centre County tract road-length estimates — audit

## Result in brief

The recommended estimate is the **unique, in-tract portion of each road line after clipping to the supplied Centre County boundary**, measured in NAD83 / Pennsylvania North (EPSG:32128). The total across 41 Centre County tracts is **6,580.57 km**. This is a 2D length of the supplied line inventory—not unique route mileage, travel distance, a 3D road-surface length, or a survey/legal measurement.

Feature-assignment rules materially change tract-level results even when countywide totals are conserved. Assigning a whole feature to one tract by its midpoint or greatest overlap preserves the same countywide total but moves length among tracts. Copying each entire feature to every tract it intersects raises the total by **4,389.96 km (66.7%)**. The CSV contains tract-specific estimates, feature counts, deltas against the clipped estimate, and two geographic-support diagnostics.

## Inputs and selection

| Input | Layer / selection | Use |
|---|---|---|
| `roads_pa.gpkg` | `roads`; `county_geoid == "42027"` | Road line inventory; `LINEARID` used as the source feature identifier. |
| `tracts_pa.gpkg` | `tracts`; `GEOID` starts with `42027` | The 41 reporting polygons. |
| `counties.geojson` | `GEOID == "42027"` (Centre County) | Outer county boundary used to exclude line portions outside Centre County. |

All three layers declare EPSG:4326. The selected road inventory has **8,123 unique `LINEARID` LineStrings**, with no null, empty, invalid, or duplicate-ID features. All MTFCC codes were retained; no road-class or access filter was applied. Counts by MTFCC: S1400 6,709; S1740 658; S1200 307; S1630 154; S1500 105; S1780 60; S1750 47; S1730 34; S1100 29; S1710 12; S1640 8. `RTTYP` is null on 2,029 records. Thus this is a measure of the supplied coded line inventory, not a verified public-road-only or drivable-road total. No source vintage, positional-accuracy statement, or explicit road-inclusion specification was present in the inspected inputs.

## Method definitions

1. **Recommended — `roads_unique_clipped_km`.** Transform source linework and polygons to EPSG:32128 (metres), intersect each road with the supplied Centre County polygon, then intersect that county-bounded linework with the 41 tract polygons. Sum the in-tract line portions. Where the same road line overlaps a shared tract boundary and consequently appears in more than one intersection, subtract the duplicated coincident segment and assign it once to the lexicographically lowest intersecting tract `GEOID`. This deterministic boundary convention prevents double counting; it is not a claim of legal ownership of boundary roads.
2. **`roads_midpoint_full_feature_km`.** Assign the entire county-clipped source feature length to the tract containing the point halfway along its length. If the point is on a tract boundary, use the lowest intersecting `GEOID`.
3. **`roads_largest_overlap_full_feature_km`.** Assign the entire county-clipped feature length to the tract with the greatest positive line-intersection length; break ties by lowest `GEOID`.
4. **`roads_full_length_per_intersected_tract_km`.** Deliberately naive comparator: assign the entire county-clipped feature length to every tract with positive-length intersection. A crossing road is counted more than once.
5. **Boundary and support diagnostics.** `roads_raw_intersection_km` is the sum of direct county-clipped road/tract intersections before shared-boundary de-duplication; `shared_boundary_duplicate_removed_km` is the removed overlap by tract. `roads_tract_only_no_county_clip_km` repeats the unique-clip calculation without first clipping roads to the supplied county polygon. `county_clip_reduction_vs_tract_only_km` is that support difference, not an assignment method.

All whole-feature alternatives use the same county-clipped input geometry and its full remaining length, so differences isolate allocation policy rather than road class or outer geographic extent. Lengths in the CSV are in km, rounded to six decimal places for the file; this does not imply millimetre source accuracy.

## Aggregate comparison

| Measure | Countywide sum (km) | Difference from recommended clipped estimate |
|---|---:|---:|
| Unique clipped portions in tracts (recommended) | **6,580.57** | — |
| Whole feature to midpoint tract | 6,580.57 | Conserves total; reallocates among tracts |
| Whole feature to largest-overlap tract | 6,580.57 | Conserves total; reallocates among tracts |
| Whole feature to every intersected tract | 10,970.53 | **+4,389.96 km (+66.7%)**, double-counted |
| Raw tract intersections before shared-boundary de-duplication | 6,770.58 | +190.02 km (+2.89%) from duplicated boundary linework |
| Tract-only support, without county-boundary crop | 6,717.97 | +137.40 km (+2.05%) beyond the county-clipped estimate |

Midpoint assignment differed from clipped length in all 41 tracts: median absolute tract difference **9.62 km**, maximum **+73.49 km** in GEOID `42027011402` (tract-level differences range from −66.1% to +98.2%). Largest-overlap assignment also differed in all 41: median absolute difference **5.37 km**, maximum **+128.24 km** in `42027010500` (−48.7% to +16.3%). These are redistribution effects, not changes in the countywide line-length inventory.

Copying a whole line into every intersected tract increases every tract relative to the clipped estimate; median tract increase is **64.36 km** (median relative increase 127.2%), with increases ranging from 13.9% to 770.2%. The greatest absolute tract overstatement is **+350.00 km** in `42027011001`. There are **526** county-clipped road features intersecting more than one tract; 7,931 county-clipped features produce 8,628 positive road–tract pairs.

Directly summing intersections duplicates **190.02 km** along shared tract boundaries across 28 tracts; the largest tract-level duplicate is 24.41 km in `42027010902`. The unique-clipped method removes those overlaps once. County clipping removes **137.40 km** from roads selected by the county attribute because those portions lie outside the supplied county polygon; the largest tract support reduction is 42.77 km in `42027010100`.

## CRS, geometry, and validation

- Chosen measurement CRS: **EPSG:32128, NAD83 / Pennsylvania North**, a metre-based projected CRS whose stated area of use includes Centre County. It covers the full road and tract extent. Lengths are planar 2D lengths, converted from metres to kilometres by division by 1,000.
- Independent length-model check: county-clipped planar total is 6,580.566 km; WGS84 ellipsoidal geodesic length on the transformed county-clipped lines is 6,580.569 km (difference about **−0.00004%**). Representative source features near 300 m, 1 km, and 52 km differed from WGS84 geodesic lengths by about +0.00018%, +0.00198%, and −0.00151%, respectively. This supports the selected projection for this estimate but is not a positional-accuracy assessment.
- Feature accounting: 8,123 county-coded source lines; 7,931 have positive-length intersection with the county polygon (192 have none). All 7,931 county-clipped features are assigned to at least one selected tract; unique-clipped tract lengths reconcile to the county-clipped line total within floating-point tolerance. Midpoint and largest-overlap allocations each assign every county-clipped feature once. County-clipped intersections total 8,628 positive road–tract pairs.
- The CSV has 41 rows, 41 unique tract GEOIDs, and no missing values. All measurement/count fields are finite and nonnegative. Per-tract values are reported to 0.001 km in display-level interpretation; finer digits are retained only for reproducibility.

## Material limitations / interpretation

- The supplied county and tract polygon layers do **not** geometrically nest exactly. In EPSG:32128, the tract union has about 63.09 km² outside the supplied county polygon, while about 74.14 km² of the county polygon lies outside the tract union. These may reflect different vintages, generalization, or other source differences; no lineage metadata were available to resolve the cause. Despite this mismatch, the county-clipped road linework used here is fully covered by at least one selected tract, so all county-bounded road length was allocated. Exact attribution near tract boundaries remains dependent on the provided geometry versions and the stated tie rule.
- `county_geoid` selection alone is not an exact county clip: the source linework totals 6,717.97 km, while clipping to the supplied Centre County polygon leaves 6,580.57 km. The recommended estimate uses the county polygon as the outer support, rather than treating every county-coded line’s full geometry as in-county.
- Roads may be represented as separate carriageways, ramps, local/access/parking-related linework, or otherwise duplicated in the source. No deduplication or class filtering was attempted. The total should not be described as unique route distance or total publicly maintained mileage without source-specific verification.
- Geometries are 2D and the source positional accuracy/vintage is unknown. More decimal places do not improve real-world accuracy; these are inventory-based estimates rather than survey-grade measurements.

## Deliverables

- `tract_road_method_comparison.csv` — one row per tract, method estimates, method deltas, boundary diagnostics, support sensitivity, and feature counts.
- `audit.md` — this method and validation record.
'''
(w/'audit.md').write_text(audit,encoding='utf-8')
state={
 'objective':'Estimate road-line length within each Centre County, PA census tract and compare alternative tract assignment rules.',
 'definitions':{
  'study_area':'Centre County, PA; county GEOID 42027; tract GEOID prefix 42027.',
  'primary_quantity':'2D line length physically within both supplied county polygon and a selected tract polygon, with coincident shared-tract-boundary road segments counted once.',
  'inventory':'All source roads layer features with county_geoid == 42027; all MTFCC classes retained; LINEARID feature identity.',
  'units':'Kilometres in output; planar lengths calculated in metres.'},
 'selected_method':'Transform to EPSG:32128, crop source road geometry to supplied Centre County polygon, intersect with 41 tract polygons, measure intersection linework; remove exact shared-boundary overlap per source road and assign duplicates to lexicographically lowest tract GEOID. Compare to whole-feature midpoint, largest-overlap, and full-length-to-every-intersected-tract allocations.',
 'inputs':[
  {'path':'roads_pa.gpkg','layer':'roads','selection':'county_geoid == 42027','source_crs':'EPSG:4326','features':8123,'fields_used':['LINEARID','county_geoid','MTFCC','RTTYP'],'provenance':'Local supplied input; vintage/positional accuracy metadata not available.'},
  {'path':'tracts_pa.gpkg','layer':'tracts','selection':'GEOID starts with 42027','source_crs':'EPSG:4326','features_selected':41,'fields_used':['GEOID','NAMELSAD','NAME'],'provenance':'Local supplied input; vintage metadata not available.'},
  {'path':'counties.geojson','selection':'GEOID == 42027','source_crs':'EPSG:4326','features_selected':1,'use':'Outer county clip and support validation; geometries do not perfectly nest with the selected tract union.'}],
 'verified_evidence':{
  'crs':'EPSG:32128 NAD83 / Pennsylvania North; projected units metres; area of use includes Centre County.',
  'source_geometry':'8,123 LineStrings; 0 null, empty, invalid; 8,123 unique LINEARID; RTTYP null on 2,029.',
  'county_clip':'7,931 features with positive county-boundary length; 192 no positive county-boundary length; clipped line total 6,580.566 km.',
  'tract_overlay':'8,628 positive road-tract pairs; 526 county-clipped features intersect >1 tract; no county-clipped road length left unassigned.',
  'boundary_dedup':'190.019 km repeated in direct county-clipped intersections, removed once by deterministic GEOID priority.',
  'independent_length_check':'Planar county-clipped 6,580.566 km vs WGS84 geodesic 6,580.569 km; relative difference about -0.00004%.',
  'polygon_mismatch':'Tract union extends 63.09 km2 outside county polygon; county extends 74.14 km2 outside tract union. Road linework clipped to county is nevertheless covered by tract union.'},
 'artifacts':['tract_road_method_comparison.csv','audit.md'],
 'completed_operations':['Inspected supplied layers, CRS, schema, geometry health and feature semantics.','Selected EPSG:32128 based on local area of use and metre units.','Clipped county-coded roads to supplied county polygon; overlaid county-clipped linework with selected tract polygons.','Calculated unique clipped lengths, midpoint and maximum-overlap whole-feature allocations, and full-length-per-intersected-tract comparator.','Audited duplicated shared-boundary linework and county-boundary support sensitivity.','Validated feature accounting, output row IDs, totals, assignment counts, and geodesic length check.'],
 'validation_gates':{'source_crs_and_units':'passed','geometry_accounting':'passed','feature_assignment_unique_or_multiplicity_documented':'passed','grouped_total_reconciliation':'passed','geodesic_independent_check':'passed','tract_count_and_csv_integrity':'passed','source_vintage_and_positional_accuracy':'unresolved; explicitly limited in audit','county_vs_tract_polygon_vintage_consistency':'unresolved; mismatch quantified and disclosed'},
 'unresolved_assumptions':['Provided roads inventory is the intended source population; no road class or public-access filter was inferable/required.','Source positional accuracy, vintage and centerline/carriageway semantics are unknown.','County and tract polygon lineage differ or otherwise do not geometrically nest; boundary-level tract attribution depends on supplied geometries and tie rule.'],
 'next_action':'Deliver the CSV and audit; use a common-vintage county/tract/roads source and class-specific road definition if authoritative public-road estimates are required.'
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print('created',[(p.name,p.stat().st_size) for p in [w/'audit.md',w/'skill_task_state.json',w/'tract_road_method_comparison.csv']])