from pathlib import Path
import os, json
ws=Path(os.environ['AGENT_WORKSPACE'])
md='''# Florida county shape screening — assumptions and interpretation

## Purpose and scope

This is a **geometry-only screening exercise**, not a measure or prediction of actual service-delivery performance. It asks whether county footprint shape could flag places for follow-up. It does not measure travel time, road or ferry access, staffing, service locations, population distribution, demand, terrain, or the locations of residents within a county. Treat the scores as descriptive indicators, not causal evidence or a funding/eligibility rule. No composite “difficulty” score or cutoff was imposed.

## Input and analytical unit

- Input: `counties.geojson` in the assigned read-only input directory. Its GeoJSON collection name is `pilot_counties_five_states`; CRS is CRS84 / longitude-latitude (equivalent coordinate reference to EPSG:4326 for this use). The input does not state a boundary vintage, scale/generalization, or source lineage.
- Selected Florida features by `STATEFP == 12`: 67 counties; `GEOID` is unique and was used as the stable key. One output row/feature per county; multipart counties were **not** exploded or dissolved.
- Florida geometry check: 63 Polygon and 4 MultiPolygon rows; no null or empty geometries; all 67 are valid polygonal geometries; zero interior rings. Original geometries were not repaired or simplified in the deliverable. The four multipart records are Monroe, Lee, Pinellas, and Franklin.
- The input `CENSUSAREA` attribute is retained as supplied, but its units/lineage were not independently documented in the input and it was not used in the shape calculations.

## Primary descriptor and ranking

Primary score is the square-standardized perimeter shape index:

`SI = P / (4 * sqrt(A))`

where `A` is planar polygon area in m² and `P` is planar boundary length in m. Higher SI means more boundary length relative to area under this definition. It is a **shape descriptor**, not a universally calibrated measure of delivery difficulty. `si_3086_rank` orders counties from highest score (rank 1) to lowest. Scores are dimensionless; ranks are relative only to these 67 Florida records.

- Primary CRS: **EPSG:3086, NAD83 / Florida GDL Albers**, metre units, an equal-area projection suitable for statewide Florida comparisons. Geometry was transformed from its input CRS, not relabelled. The submitted GeoPackage stores the original county shapes transformed to EPSG:3086; it does not store simplified geometries.
- Perimeter follows Shapely polygon-boundary semantics: all component exterior and interior rings count. No holes were present. For a MultiPolygon, the feature is measured as a whole and the lengths of its parts contribute to total boundary length; it remains one county observation.
- Supporting `area_km2_3086` and `perimeter_km_3086` are in km² and km. `component_count` counts polygon components, not holes.

## Ranking sensitivity performed

Five perimeter-based SI scenarios were ranked descending, with the EPSG:3086 result as baseline:

1. `si_3086`: baseline planar SI in EPSG:3086.
2. `si_5070`: planar SI after transformation to NAD83 / Conus Albers (EPSG:5070), an alternative equal-area projection.
3. `si_geodesic`: WGS84 ellipsoidal area and perimeter from `pyproj.Geod`, computed on the input longitude/latitude geometries.
4. `si_simplify500m`: SI after topology-preserving simplification at 500 m in EPSG:3086.
5. `si_simplify2000m`: same at 2,000 m.

The simplification tests are **stress tests**, not proposed preprocessing. The input has no declared mapping scale or generalization tolerance to justify either tolerance; the unsimplified geometry remains the primary measurement. No geometries were repaired. Rank correlation statistics below compare each scenario's county ranks with baseline ranks. `top-10 overlap` is the number of counties shared with baseline's top ten.

| Scenario | Spearman rho vs baseline | Kendall tau vs baseline | Top-10 overlap | Largest absolute rank shift | Mean absolute rank shift |
|---|---:|---:|---:|---:|---:|
| EPSG:3086 baseline | 1.0000 | 1.0000 | 10/10 | 0 | 0.00 |
| EPSG:5070 | 0.9997 | 0.9937 | 10/10 | 2 | 0.21 |
| WGS84 geodesic | 0.9999 | 0.9982 | 10/10 | 1 | 0.06 |
| 500 m simplification | 0.9989 | 0.9846 | 10/10 | 3 | 0.51 |
| 2,000 m simplification | 0.9921 | 0.9421 | 9/10 | 9 | 1.58 |

Interpretation: the perimeter-based ordering is highly stable to the two projection/geodesic choices and to a 500 m generalization stress test. The top four (Monroe, Franklin, Pinellas, Escambia) remain in the top four in all five scenarios, though Pinellas and Escambia exchange places. Nine counties appear in the top ten in every scenario; Nassau is replaced by Sumter only in the 2 km stress test. Rankings outside the leading group also move: the largest rank ranges across these five scenarios are Miami-Dade 30–39, Citrus 49–58, Levy 24–30, and Martin 15–20. Thus broad high-rank screening is more stable than exact rank claims for some counties, especially under substantial boundary generalization.

The sensitivity CSV also reports two **different descriptors**, not additional versions of the same SI ranking:

- `elongation_mrr_3086` is the long/short side ratio of each county's minimum rotated rectangle (larger is more elongated). Its rank correlation with baseline SI ranks is only 0.241. Elongation and perimeter complexity identify different geometries and should not be combined without a substantive weighting rationale.
- `perimeter_area_km_inv` is P/A in km⁻¹, with its descending rank. Its rank correlation with SI ranks is 0.458. P/A is size-dependent and should not be interpreted as a size-normalized shape ranking. It is included as a contrast, not as the recommended screen.

`rank_min_5_scenarios`, `rank_max_5_scenarios`, and `rank_range_5_scenarios` show each county’s best/worst (numerically lowest/highest) rank among the five SI scenarios. `top10_count_5_scenarios` counts the scenarios in which it ranks in the top ten. This is not an average or ensemble rank.

## Geographic interpretation and limits

The highest SI values are Monroe (3.260; rank 1 in all five scenarios), Franklin (2.297; rank 2 in all five), Pinellas (1.907), and Escambia (1.806). Visual review of the county geometry supports that high scores are associated with complex coastal/island outlines or separated pieces in some leading cases (notably the Keys in Monroe). This is a plausible geometric explanation, not evidence that service delivery is difficult there. A county’s coastline may increase geometric perimeter even when that boundary is irrelevant to the actual delivery task; disconnected islands may matter greatly for some services and not others. County footprints do not encode routes, bridges, ferries, service-area operations, or where demand occurs.

The high cross-projection rank stability does not remove sensitivity to the input boundary’s vintage, scale, or digitizing detail. Perimeter metrics can respond strongly to such representation choices. The source provides no metadata to quantify that uncertainty. No county coverage gap/overlap assessment, network analysis, population-weighted service access analysis, or validation against observed delivery outcomes was performed. No universal shape threshold is asserted.

For operational use, pair this screen with service-specific evidence (e.g., populated-island separation, road/ferry travel times to service sites, demand-weighted coverage and staff capacity), define an appropriate geographic scale, and examine the actual outlier geometries before acting.

## Deliverables and technical checks

- `county_shape_sensitivity.csv`: one row per county, scores/ranks for all scenarios and supporting descriptors.
- `screening.gpkg`: layer `fl_county_shape_screen`, one unsimplified county feature per row in EPSG:3086 with source identifiers/attributes and the same screening fields.
- Checks passed: 67 records retained with unique GEOIDs; no null/empty/invalid input geometries; all metric values/ranks joined by GEOID; output GeoPackage re-read successfully with 67 valid polygonal geometries in EPSG:3086; primary scores and ranks matched the tabular calculations. No repairs, drops, or component explosions were applied.
'''
(ws/'assumptions.md').write_text(md)
state={
 'objective':'Compare Florida county polygon shape as a screening indicator for possible service-delivery difficulty; assess ranking stability and interpretation.',
 'definitions':{'unit':'one county feature, selected STATEFP=12','primary_metric':'square-standardized shape index P/(4*sqrt(A)); higher score is only a relative geometric screening flag','holes':'all rings count; input Florida set has 0 interior rings','multipart':'aggregate full feature geometry; preserve one record per county','interpretive_limit':'geometry alone does not establish actual service-delivery difficulty'},
 'method':{'primary_crs':'EPSG:3086 NAD83 / Florida GDL Albers, metres','primary_measure':'planar area/perimeter; SI rank descending','sensitivity':['EPSG:5070 planar SI','WGS84 ellipsoidal geodesic SI','topology-preserving 500m simplification stress test','topology-preserving 2000m simplification stress test'],'other_descriptors':['minimum-rotated-rectangle elongation','perimeter/area diagnostic, size-dependent']},
 'inputs':[{'path':'input/counties.geojson','observed_crs':'CRS84 / longitude-latitude','feature_count_all_states':442,'florida_features':67,'attributes':['id','GEOID','STATEFP','COUNTYFP','NAME','LSAD','CENSUSAREA'],'boundary_vintage_scale_provenance':'not present in supplied file; CENSUSAREA units not independently documented'}],
 'verified_evidence':{'Florida_geom_types':{'Polygon':63,'MultiPolygon':4},'null_empty_invalid':0,'holes':0,'unique_GEOID':67,'multipart_counties':['Monroe','Lee','Pinellas','Franklin'],'rank_stability':{'EPSG:5070_spearman':0.9996807407,'EPSG:5070_top10_overlap':10,'geodesic_spearman':0.9999201852,'geodesic_top10_overlap':10,'simplify_500m_spearman':0.9988825924,'simplify_500m_top10_overlap':10,'simplify_2000m_spearman':0.9920983319,'simplify_2000m_top10_overlap':9,'elongation_rank_spearman':0.2410407854,'perimeter_area_rank_spearman':0.4584164738}},
 'artifacts':['county_shape_sensitivity.csv','screening.gpkg','assumptions.md'],
 'completed_operations':['filtered Florida rows','audited geometry types/validity/ID uniqueness','calculated projected and geodesic shape scores','compared ranks across projection/geodesic/generalization scenarios','created and re-read GeoPackage','wrote assumptions and sensitivity data'],
 'unresolved_assumptions':['boundary vintage and source scale unavailable','no evidence about roads, ferry access, service sites, populations, demand, or performance','simplification tolerances are stress tests, not scale-justified alternatives'],
 'validation_gates':{'67_counties_retained':True,'unique_ids':True,'valid_geometry':True,'crs_units_documented':True,'roundtrip_gpkg_checked':True,'ranking_correlations_computed':True,'actual_access_performance_validated':False},
 'next_action':'Use the geometric ranking only to prioritize follow-up; combine with service-specific network/access and demand data before operational decisions.'
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('wrote docs/state', (ws/'assumptions.md').stat().st_size, (ws/'skill_task_state.json').stat().st_size)
