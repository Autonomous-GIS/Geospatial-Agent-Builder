import os, json, math
from pathlib import Path
import pandas as pd
ws=Path(os.environ['AGENT_WORKSPACE'])
s=json.loads((ws/'analysis_summary.json').read_text())
county=s['county_spatial_projected_km']; geod=s['county_spatial_geodesic_km']; tagged=s['county_geoid_53033_projected_km']; traw=s['tract_raw_overlay_km']; tex=s['tract_exclusive_km']; gap=county-tex
other=county-tagged; dupkm=11.17509382483691; dedup=county-dupkm
rows=[
 {'estimate':'County spatial clip — all source line records (recommended county measure)','method':'Spatially select all road-source features in a bbox enclosing King County; clip to supplied King boundary; sum 2D lengths in EPSG:32610. Preserve source records/overlaps.','length_km':county,'feature_count':s['county_spatial_projected_positive_features'],'delta_from_county_spatial_km':0.0,'delta_pct':0.0,'interpretation':'Countywide represented linework clipped to King County; inventory, not unique-road or routing distance.'},
 {'estimate':'County geodesic check','method':'Same spatially clipped linework transformed to EPSG:4326; sum ellipsoidal segment lengths on the WGS84 ellipsoid.','length_km':geod,'feature_count':s['county_spatial_projected_positive_features'],'delta_from_county_spatial_km':geod-county,'delta_pct':(geod/county-1)*100,'interpretation':'Independent measurement model on same population; +0.033% relative to planar UTM estimate.'},
 {'estimate':'County attribute-filtered alternative (county_geoid=53033)','method':'Filter source to county_geoid 53033, then spatially clip to supplied King County boundary and measure in EPSG:32610.','length_km':tagged,'feature_count':s['county_geoid_53033_positive_features'],'delta_from_county_spatial_km':tagged-county,'delta_pct':(tagged/county-1)*100,'interpretation':'Omits 314 positive-length source records tagged to adjacent counties but crossing the King boundary; see adjacent-geoid row.'},
 {'estimate':'Adjacent-county-tagged pieces inside King','method':'From spatially clipped county population, sum geometries whose county_geoid is not 53033.','length_km':other,'feature_count':sum(v for k,v in s['source_county_geoid_feature_counts'].items() if k!='53033'),'delta_from_county_spatial_km':other,'delta_pct':(other/county)*100,'interpretation':'Reconciles the county-tagged estimate to the spatial estimate; components tagged 53037, 53061, 53053, 53007.'},
 {'estimate':'Tract intersections — raw, double-counting shared borders','method':'Intersect county-clipped source linework separately with each tract polygon; sum all tract results without resolving coincident boundary segments.','length_km':traw,'feature_count':'','delta_from_county_spatial_km':traw-county,'delta_pct':(traw/county-1)*100,'interpretation':'Not recommended for summed county total; shared-border road pieces are counted in multiple tracts.'},
 {'estimate':'Tract accounts — exclusive boundary allocation','method':'Intersect source linework with the union of county-clipped tracts; allocate each line portion to one tract only, assigning coincident shared-border portions to the lexicographically smallest intersected GEOID.','length_km':tex,'feature_count':'','delta_from_county_spatial_km':tex-county,'delta_pct':(tex/county-1)*100,'interpretation':'Sum of tract_road_accounts.csv. Shortfall is linework in county portions not covered by supplied tract union.'},
 {'estimate':'Exact repeated LINEARID + geometry dedup sensitivity','method':'County spatial clip after removing extra records with the same LINEARID and identical clipped geometry (1e-6 m equality check).','length_km':dedup,'feature_count':s['county_spatial_projected_positive_features']-36,'delta_from_county_spatial_km':dedup-county,'delta_pct':(dedup/county-1)*100,'interpretation':'Sensitivity only; source-record inventory preserves these 36 repeated records (11.175 km). Confirm identifier semantics before adopting.'},
]
pd.DataFrame(rows).to_csv(ws/'length_reconciliation.csv',index=False,float_format='%.9f')
summary={**s,'reconciliation':{'county_minus_tagged_km':county-tagged,'non_53033_tagged_inside_county_km':other,'raw_tract_excess_over_exclusive_km':traw-tex,'county_minus_tract_accounts_km':gap,'exact_duplicate_linework_km':dupkm,'exact_duplicate_dedup_sensitivity_km':dedup}}
(ws/'analysis_summary.json').write_text(json.dumps(summary,indent=2))
validation=f'''# King County road-length inventory — validation and interpretation

## Recommended measure

Report **{county:,.3f} km** ({county/1.609344:,.3f} mi) as the countywide **represented road-line inventory**: all supplied road-line records that intersect the supplied King County boundary, clipped to that boundary, measured in EPSG:32610 (WGS 84 / UTM zone 10N; metres). No road-class filter or source-record deduplication was applied. This is not unique roadway centerline length, lane-kilometres, network distance, accessibility, or routing distance.

For tract reporting, use the `road_length_km` values in `tract_road_accounts.csv`, with the documented exclusive boundary allocation. Their sum is **{tex:,.3f} km**, not a county-total substitute: the supplied tract polygons cover less area than the supplied county boundary. Keep the **{gap:,.3f} km** county-minus-tract-support difference unallocated rather than forcing it into a tract without a spatial basis.

## Data and population

- Inputs: `roads_wa.gpkg` (layer `roads`), `counties.geojson`, and `tracts_wa.gpkg` (layer `tracts`), read from the supplied input directory. The supplied source files do not establish an authoritative vintage/date in the inspected attributes; no date is inferred.
- King County selected by GEOID `53033`; the boundary source contains one King feature. Census tracts selected by `STATEFP=53` and `COUNTYFP=033`: **{s['tract_count']} unique GEOIDs**.
- All line records were retained regardless of `RTTYP`/`MTFCC`, including overlapping/parallel features and different feature classes. This measures the supplied linework population; it does not assert every record is a motor-vehicle road or that the network is complete.
- Source roads were read from a geographic bounding box that fully encloses the King boundary, then selected by actual geometric intersection. County-spatial population: **{s['county_spatial_projected_positive_features']:,}** positive-length clipped records from 112,998 candidate lines. The 66,653 records filtered by `county_geoid=53033` are a separate alternative, not the spatial population.

## Method and reconciliation

1. Confirmed source layers declare EPSG:4326. Reprojected roads, county boundary, and tracts to EPSG:32610 before clipping/intersection and measured planar 2D lengths in metres; converted to kilometres. King County is within UTM zone 10N. No CRS was assigned or guessed.
2. County estimate: clip every spatially intersecting road record to the King boundary and sum all lineal portions. Multipart/collection line components were retained; point-only contacts contribute zero.
3. Tract estimate: first clip each tract polygon to the county boundary. Independently intersect each road with the tract union and derive the direct union length (**{s['tract_union_projected_km']:,.3f} km**). Tract-specific overlays without boundary handling sum to **{traw:,.3f} km**, overstating the tract-union inventory by **{traw-tex:,.3f} km** because coincident road portions on shared tract borders appear in more than one tract. The account CSV assigns such repeated portions once, to the smallest intersected GEOID. Exclusive tract sum is **{tex:,.3f} km**, matching the independently measured tract-union result within **{s['aggregate_check_abs_diff_km']:.3g} km** floating-point tolerance.
4. The tract-exclusive result is **{gap:,.3f} km ({(gap/county)*100:.3f}%)** below the county total. Tract-union area is **{s['tract_union_area_km2']:,.3f} km²**, versus county area **{s['county_area_km2']:,.3f} km²**: a **{s['tract_area_shortfall_km2']:,.3f} km²** spatial-support gap in the supplied polygons. The tract union shows no material area overlap (sum and union area agree to numerical precision). This is a boundary/source support mismatch, not a reason to inflate tract totals.
5. County-geoid alternative: **{tagged:,.3f} km**, {tagged-county:,.3f} km ({(tagged/county-1)*100:.3f}%) below the spatial estimate. The spatially clipped features include **{other:,.3f} km** on **314** records tagged to other county GEOIDs (53037, 53061, 53053, 53007) that cross into the King boundary. Spatial clipping is preferred for an in-boundary inventory; filtering by county tag alone drops those in-boundary portions.
6. Ellipsoidal check of the same clipped geometry: **{geod:,.3f} km**, **{geod-county:+.3f} km ({(geod/county-1)*100:+.3f}%)** versus projected UTM. The small difference is consistent with differing measurement models; the planar UTM result is the primary local/regional measure. Deterministic min/median/max feature spot checks also had projected-vs-geodesic differences of centimetres on the median and about 24.7 m on the longest sampled 81.2 km feature.
7. Exact-repeat sensitivity: **36** county-clipped extra rows share a `LINEARID` and identical clipped geometry with another record; they represent **11.175 km**. They remain included in the requested source-feature inventory. If the intended target is unique physical centerline, confirm `LINEARID` uniqueness semantics and deduplicate exact repeats (sensitivity total **{dedup:,.3f} km**) before publication; do not use geometry-only deduplication to merge separate carriageways or roads.

## Quality checks

- County boundary: 1 MultiPolygon; **0** null, empty, or invalid geometries.
- Tracts: **495** MultiPolygons; **0** null, empty, or invalid geometries; 495 distinct GEOIDs.
- County spatial road candidates: 112,998 LineStrings; **0** null, empty, or invalid geometries. County-clipped positive line records: {s['county_spatial_projected_positive_features']:,}; no nonline road geometry was present in source.
- Source CRS was verified as EPSG:4326 for all three datasets; output measurement CRS EPSG:32610 uses metres. No degree-valued length was measured.
- Per-tract values are finite and nonnegative; all 495 tract IDs are present. One tract has zero allocated road length. Sum of CSV `road_length_km` equals **{tex:,.9f} km**; it matches direct road length in the tract union to numerical tolerance.
- County spatial clipped features include 36 repeated `LINEARID`/identical-geometry extra rows; duplicates and overlapping road records were not silently removed. Duplicate and class inclusion choices materially define what the result represents.

## Deliverables and limits

- `tract_road_accounts.csv`: one row per King County tract, exclusive assigned length plus raw overlay and boundary-overlap diagnostics.
- `length_reconciliation.csv`: independently derived county and tract totals, alternatives, differences, and method notes.
- This validation note. `analysis_summary.json` is a supplementary machine-readable calculation summary.

All lengths describe the supplied geometries as stored. They do not establish source completeness, road eligibility for a particular travel mode, network connectivity, or unique physical road length. Tract boundary assignment is deterministic but arbitrary for shared-boundary lines; use that rule consistently when comparing tracts. Projection/ellipsoid results are based on stored vertices and do not reconstruct unsampled road curvature.
'''
(ws/'validation.md').write_text(validation)
state={
 'objective':'Prepare King County, WA road-length inventory countywide and by census tract; independently estimate and reconcile material differences.',
 'definitions':{'county_measure':'Sum of all source road-line feature portions within supplied GEOID 53033 boundary; feature inventory, all supplied classes, duplicates preserved.','tract_measure':'Per-tract within-county linework, exclusive partition; shared-boundary portions assigned to smallest intersected GEOID.','units':'km, derived from planar metres.'},
 'selected_method':'Spatially query a bbox enclosing county, clip linework against county/tract union in projected EPSG:32610, measure planar 2D length; independent WGS84 geodesic county check; compare county_geoid attribute subset.',
 'inputs':[{'path':'roads_wa.gpkg','layer':'roads','crs':'EPSG:4326','features_bbox':112998,'date':'not established from inspected metadata'}, {'path':'counties.geojson','county_GEOID':'53033','crs':'EPSG:4326','features':1}, {'path':'tracts_wa.gpkg','layer':'tracts','county_filter':'STATEFP=53, COUNTYFP=033','crs':'EPSG:4326','features':495}],
 'verified_artifacts':['tract_road_accounts.csv','length_reconciliation.csv','validation.md','analysis_summary.json'],
 'completed_operations':['Audited CRS, geometry types, null/empty/validity, and identifiers.','Clipped all spatially selected road features to county boundary and measured in UTM 10N.','Computed county-tagged alternative and geodesic independent measurement check.','Intersected with tract union; quantified raw boundary double counting and allocated shared-border linework once.','Validated tract account aggregate against direct road length in tract union.','Quantified exact repeated LINEARID+geometry sensitivity.'],
 'key_results_km':{'county_spatial_planar':county,'county_geodesic':geod,'county_geoid_filter':tagged,'tract_raw_overlay':traw,'tract_exclusive_sum':tex,'county_minus_tract_support':gap},
 'unresolved_assumptions':['Road class eligibility unspecified; all supplied road-line classes retained.','Source vintage/date and completeness are not established from inputs.','Whether goal is raw source-feature inventory or unique physical network is unspecified; source records preserved, with exact-repeat sensitivity disclosed.','Tract and county polygon supports differ; unallocated linework remains county-only rather than assigned arbitrarily.'],
 'validation_gates':{'known_crs_units':'pass','geometry_population_audit':'pass','county/tract scope':'pass; tract union gap documented','per_feature_finite_nonnegative':'pass','tract aggregate invariant':'pass within floating point tolerance','independent measurement check':'pass; geodesic +0.033%, documented','duplicates':'reported/preserved; exact duplicate sensitivity reported'},
 'next_action':'Deliver the three requested files; confirm desired road classes and unique-road versus source-feature policy if a non-inventory transport measure is needed.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('created:',[(p.name,p.stat().st_size) for p in [ws/'tract_road_accounts.csv',ws/'length_reconciliation.csv',ws/'validation.md',ws/'skill_task_state.json']])
print('csv rows',len(pd.read_csv(ws/'tract_road_accounts.csv')),len(pd.read_csv(ws/'length_reconciliation.csv')))
print('tract csv sums',pd.read_csv(ws/'tract_road_accounts.csv').road_length_km.sum(),pd.read_csv(ws/'tract_road_accounts.csv').raw_tract_intersection_km.sum())