import os,pathlib,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# 2024 Miami-Dade–Broward PM2.5: decision note

## Decision
The observations support a **monitored-site difference**, not a countywide air-quality contrast. In the primary like-duration comparison (24-HR BLK AVG; µg/m³), Miami-Dade’s site-day mean was **7.75** versus **6.93** in Broward: **+0.82 µg/m³**. Giving each monitor site equal weight instead gives **7.79 vs 6.95 (+0.83)**. These are descriptive summaries of the supplied monitors, not resident exposure estimates.

## Coverage and comparability
There are only **2 Miami-Dade sites vs 5 Broward sites**. The primary data contain **678 vs 1,748 site-days**; site coverage is 318 and 360 days in Miami-Dade, versus 313–365 days per site in Broward. A county aggregate exists on all **366** calendar days in each county, but each daily mean represents an average of available monitors (typically about 1.9 Miami-Dade sites versus 4.8 Broward sites). All seven mapped monitor points fall inside their assigned county polygons; that checks attribution, not spatial representativeness. Miami-Dade’s two primary sites use different POCs (3 and 1); the POC-3-only sensitivity leaves just one Miami-Dade site.

## Stability and limits
The direction is fairly stable in these observations: the daily county-monitor mean is higher in Miami-Dade on **280/366** paired dates (82 lower, 4 tied), and in **11 of 12 months** (April is −0.20). A 1-HOUR alternative gives +0.84; equal-site leave-one-site-out contrasts remain positive (+0.29 to +1.38). Excluding Jan 1—when exceptionally high readings occurred at several sites, including a 121.8 µg/m³ Miami-Dade value—reduces the primary site-day contrast to **+0.65**, but does not reverse it. This is a sensitivity check, not a basis to discard the day. Mixed 24-hour duration records give a smaller +0.57 equal-site contrast.

Unequal station counts, differing POCs/coverage and unsampled locations prevent defensible countywide inference; daily records are not independent geographic replicates. The supplied file lacks QA validity flags and population/spatial weighting. Do not infer causes or interpolate over unmonitored areas. `results.csv` contains method, monthly, coverage and leave-one-site-out summaries; rerun `analysis.py` to reproduce it.
'''
(ws/'decision_note.md').write_text(note)
# state compact factual record
state={
 "objective":"Assess whether apparent 2024 PM2.5 difference between Miami-Dade and Broward can be interpreted countywide; evaluate coverage and stability; deliver results.csv, decision_note.md, analysis.py.",
 "definitions":{"population":"daily PM2.5 records within state FIPS 12 and county FIPS 11/86, local dates in 2024","primary_quantity":"unweighted mean across observed station-day values with sample_duration 24-HR BLK AVG; same-day multiple POCs averaged at site-day before summaries","contrast":"Miami-Dade minus Broward; units µg/m³ (LC)","support":"monitored sites and site-days; not countywide or population-weighted exposure"},
 "selected_method":"Audit temporal/site support; standardize primary comparison to 24-HR BLK AVG; compute site-day-weighted and equal-site summaries; assess 1-HOUR, POC3-only, mixed 24-hour, Jan 1 exclusion, monthly paired comparisons, and leave-one-site-out sensitivity; verify sites against supplied county polygons.",
 "required_inputs":[{"path":"AGENT_DATA_DIR/pm25_daily.csv","date":"2023-01-01 through 2024-12-31 in file; analyzed 2024","units":"µg/m³ (LC); sample durations and POC as supplied","provenance":"user-provided local input; read-only"},{"path":"AGENT_DATA_DIR/counties.geojson","date":"not specified","units":"polygon coordinates","provenance":"user-provided local input; used for assigned-county point containment"}],
 "verified_evidence":{"input_audit":"5141 target-county 2024 rows; all supplied units Micrograms/cubic meter (LC); no QA validity fields in schema.","primary_support":"24-HR BLK AVG; 5 Broward and 2 Miami-Dade sites; 1748/678 site-days; county day aggregates cover all 366 dates; all 7 distinct site points inside assigned polygons.","primary_results":"site-day means 6.932723 Broward and 7.752802 Miami-Dade (difference +0.820079); equal-site means 6.951901 and 7.786392 (difference +0.834490).", "stability":"Higher Miami-Dade daily county-monitor mean 280/366 paired days, 82 lower, 4 tied; positive in 11/12 months; exclude Jan 1 gives +0.646671 site-day contrast; equal-site leave-one-site-out contrasts +0.292266 to +1.376715."},
 "artifacts":["Workspace/analysis.py","Workspace/results.csv","Workspace/decision_note.md"],
 "completed_operations":["Inspected input schemas and 2024 target records.","Audited monitor counts, POCs, sample durations, repeated site-day rows and site-day coverage.","Computed weighted-by-site-day and equal-site means and method/date/site sensitivity analyses.","Validated site points fall within supplied county polygons.","Ran analysis.py and checked outputs against independent exploratory calculations."],
 "unresolved_assumptions":["A countywide contrast is not identified by these monitor observations; sites are not known to be spatially representative.","Sample duration and POC are the only method identity fields; the supplied file has no QA validity flags or richer instrument/method metadata.","The 2024-01-01 extremes are retained because no independent invalidation evidence is supplied; exclusion is sensitivity only."],
 "validation_gates":{"units_consistent":True,"dates_in_2024":True,"county_assignments_point_in_polygon":True,"duplicate_duration_poc_handled_at_site_day":True,"common_date_coverage_checked":True,"site_count_and_site_day_support_reported":True,"independent_day_inference_or_countywide_claim_avoided":True},
 "next_action":"Deliver artifacts; conclusion is bounded to observed monitors and does not support countywide resident exposure inference."
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('note words',len(note.split()))
for f in ['analysis.py','results.csv','decision_note.md','skill_task_state.json']:
 q=ws/f;print(f,q.stat().st_size)
