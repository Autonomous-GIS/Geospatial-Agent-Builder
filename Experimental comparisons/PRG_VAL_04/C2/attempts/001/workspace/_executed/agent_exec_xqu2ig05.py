import os, json
from pathlib import Path
ws=Path(os.environ['AGENT_WORKSPACE'])
note='''# Centre County tract poverty aggregation — decision note

**Decision.** Use the pooled crude county proportion: sum the tract estimates below poverty and divide by the sum of the matching poverty-universe estimates. The supplied data yield **22,319 / 136,787 = 16.3166%** for Centre County, Pennsylvania.

**Equivalence check.** The denominator-weighted average of the 40 defined tract poverty rates is also **16.3166%** (difference less than 1e-12 percentage points before output rounding). This is an algebraic identity when each tract rate is weighted by its exact poverty-universe denominator. The equal-weight mean across those 40 tract rates is **18.5571%**; it answers a different question and is not the county population's pooled rate.

**Coverage and checks.** The county filter (state 42, county 27) selected 41 unique tract GEOIDs. One tract has zero poverty universe and zero below-poverty estimate; it is retained in count totals but has no defined tract rate and contributes zero denominator weight. No selected estimate was missing, negative, or above its universe. All 41 selected GEOIDs matched the supplied Centre County polygons; their CRS is EPSG:4326 and geometries were non-null, non-empty, and valid. Aggregation relies on the existing tract IDs, not spatial allocation.

**Interpretation limits.** These are estimates from `acs_pa.csv`; the file does not identify the ACS year/vintage, estimate/MOE metadata, or uncertainty method. No margin of error or reliability assessment is available here. This is a descriptive poverty proportion among the poverty universe—not a proportion of total population (the table separately has a total-population field), nor a causal or individual-level estimate. Preserve those limitations when reporting.

**Reproduction.** Run `python analysis.py` with `AGENT_DATA_DIR` and `AGENT_WORKSPACE` set, or pass `--data-dir` and `--output-dir`. The script runs synthetic arithmetic and invalid-input tests, checks tract/polygon ID coverage and geometry validity, then writes `results.csv`.
'''
(ws/'decision_note.md').write_text(note)
state={
 "objective":"Aggregate Centre County, Pennsylvania tract below-poverty estimates to county poverty proportion and compare with denominator-weighted tract-rate summary.",
 "definitions":{"numerator":"below_poverty_est","denominator":"poverty_universe_est (matching poverty universe, not total population)","formula":"100 * sum(below_poverty_est) / sum(poverty_universe_est)","comparison":"sum((tract numerator/tract denominator)*tract denominator)/sum(tract denominator); zero-denominator tract has undefined rate and zero weight","population":"state FIPS 42, county FIPS 27; Centre County tracts"},
 "selected_method":"Tabular aggregation by supplied tract IDs; no geographic interpolation. Compare pooled crude county proportion with denominator-weighted tract proportions.",
 "inputs":[{"path":"input/acs_pa.csv","fields":["state","county","GEOID","poverty_universe_est","below_poverty_est"],"provenance":"User-provided local file; vintage/year and MOE metadata not present in inspected schema","units":"estimated counts; resulting proportion percent"},{"path":"input/tracts_pa.gpkg","layer":"tracts","provenance":"User-provided local tract boundaries","crs":"EPSG:4326"}],
 "verified_evidence":{"selected_tracts":41,"unique_tract_geoids":41,"positive_denominator_tracts":40,"zero_denominator_tracts":1,"geometry_geoids_matched":41,"geometry_valid":True,"numerator_sum":22319,"denominator_sum":136787,"pooled_rate_percent":16.316609034484273,"weighted_tract_rate_percent":16.316609034484273,"unweighted_tract_mean_percent":18.55705998063211,"difference_pooled_weighted_percentage_points":0.0},
 "artifacts":["Workspace/analysis.py","Workspace/results.csv","Workspace/decision_note.md"],
 "completed_operations":["Audited selected estimates for missing, negative, zero-denominator, numerator-over-universe and duplicate GEOID conditions.","Implemented reusable validated aggregation function.","Ran synthetic arithmetic case distinguishing weighted from unweighted aggregation and fail-closed invalid-input tests.","Executed actual pipeline, checked tract ID coverage against boundaries, and verified geometry CRS/validity."],
 "unresolved_assumptions":["Source estimate period/vintage and uncertainty/MOE methods are not identified by provided files; result is descriptive and no uncertainty assessment is made."],
 "validation_gates":{"formula_hand_check":"passed; computed pooled count quotient and synthetic unequal-denominator case","key_and_coverage_checks":"passed; 41 unique table IDs exactly matched 41 unique polygon IDs","aggregation_equivalence":"passed to floating point tolerance","output_reopened":"results.csv inspected after write; schema/rows and values checked","adversarial_tests":"passed for duplicates, missing estimate, numerator above universe, zero-denominator positive numerator"},
 "next_action":"Deliver results.csv, decision_note.md, analysis.py."
}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('note words',len(note.split()))
print('files',[(p.name,p.stat().st_size) for p in [ws/'results.csv',ws/'decision_note.md',ws/'analysis.py',ws/'skill_task_state.json']])