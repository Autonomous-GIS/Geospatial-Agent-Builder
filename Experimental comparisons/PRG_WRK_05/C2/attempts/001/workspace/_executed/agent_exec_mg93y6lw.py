from pathlib import Path
import os,json
ws=Path(os.environ['AGENT_WORKSPACE'])
state={
 "objective":"Reproducibly screen Travis County, Texas census tracts for relatively high estimated poverty and limited geometric proximity to recorded OPEN hospitals; provide tract comparison, population support, and tests.",
 "definitions":{
  "geography":"Tracts with 11-digit GEOID prefix 48453; ACS and geometry joined one-to-one on GEOID.",
  "poverty_rate":"below_poverty_est / poverty_universe_est; undefined if denominator <= 0, estimates missing, negative, or below count exceeds universe.",
  "relatively_high":">= linear-interpolated 75th percentile of valid tract poverty rates (0.1501416430594901).",
  "limited_proximity":"> 10.0 km straight-line from projected tract representative point to nearest Texas inventory point marked OPEN.",
  "distance_support":"EPSG:26914 (NAD83 / UTM 14N), meters converted to km; cross-county facilities included; all recorded facility types retained.",
  "combined_decision":"INCLUDED only when both criteria met; MISSING_DATA if poverty rate or distance unavailable."
 },
 "inputs":[
  {"path":"input/acs_tx.csv","use":"tract poverty/population estimates","vintage":"not provided","units":"counts; denominator and below-poverty estimates"},
  {"path":"input/tracts_tx.gpkg","use":"tract geometry and labels","vintage":"not provided","crs":"EPSG:4326"},
  {"path":"input/hospitals.csv","use":"facility locations and OPEN status","vintage":"not provided","scope":"739 usable Texas OPEN records"},
  {"path":"input/counties.geojson","use":"county identity cross-check","vintage":"not provided","county_geoid":"48453"}
 ],
 "method":"Implemented in analysis.py; project geometries to EPSG:26914, use in-polygon representative points, nearest Euclidean facility over statewide eligible inventory, quantile-defined poverty cut and explicit binary screen.",
 "verified_results":{
  "tracts":290,"valid_poverty_rates":289,"missing_data_tracts":1,"included_tracts":9,
  "county_population_est":1330015,"included_population_est":48340,"included_poverty_universe_est":37185,"included_below_poverty_est":10903,
  "outside_county_boundary_representative_points":3,
  "sensitivity_scenarios":"50th/>10km:14 tracts/71,412 population; 75th/>5km:23/98,549; 75th/>10km:9/48,340; 75th/>15km:4/16,162; 90th/>10km:5/26,858"
 },
 "artifacts":["analysis.py","test_analysis.py","results.csv","decision_note.md","run_summary.json"],
 "completed_operations":["Inspected schemas and Travis subset counts; verified unique GEOIDs and 739 Texas OPEN records with coordinates.","Calculated ACS rates with invalid-denominator safeguards; joined tract polygons and estimates by GEOID.","Computed representative-point to nearest OPEN facility Euclidean distances; generated screening fields and population sums.","Ran sensitivity scenarios; wrote outputs and decision note.","Ran pytest: 5 passed, including end-to-end output and population reconciliation."],
 "unresolved_assumptions_and_limits":["Source vintages and ACS margins of error are absent.","One tract has zero poverty universe and is excluded from rate comparisons.","Three GEOID-selected tract representative points lie outside the supplied county polygon; treated as geometry-boundary discrepancy, not dropped.","All included facility names are generic ('Texas'); operating status, service eligibility and clinical suitability cannot be independently verified.","Straight-line distance does not represent routed travel, capacity or actual utilization; chosen percentile and 10 km cutoff are screening parameters, not validated policy standards."],
 "validation_gates":{"unique_join_keys":"passed","poverty_rate_guards":"passed","nearest_geographic_method_boundary_and_external_facility_tests":"passed","no_facility_unknown_not_zero":"passed","tract_and_population_reconciliation":"passed","tests":"5 passed"},
 "next_action":"Deliver generated artifacts; obtain current authoritative ACS and hospital data/vintage, define clinically eligible facility classes and policy thresholds before operational use."
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('state written')
