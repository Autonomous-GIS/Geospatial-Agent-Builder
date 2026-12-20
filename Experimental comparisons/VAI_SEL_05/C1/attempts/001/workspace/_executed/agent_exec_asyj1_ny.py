from pathlib import Path
import os, json
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# Harris vs Travis: 2024 recorded PM2.5

## Decision
Use the `1 HOUR` sample-duration series as the primary, consistent daily-record comparison. Average daily values within each physical monitor, then give each eligible monitor equal weight. For the primary indicator, require at least 300 valid site-days and observations in at least 10 months; this transparent completeness rule retains 9 Harris and all 3 Travis sites. The estimated site-balanced means are **10.585** for Harris and **10.053 µg/m³ (LC)** for Travis, a Harris-minus-Travis difference of **0.531 µg/m³**. These are observed-monitor summaries, not regulatory design values or population-weighted exposures.

## Why this comparison
The local inputs contain 9,029 2024 records: 10 physical sites in Harris and 3 in Travis. The county GeoJSON confirms FIPS/name assignments and that all listed monitor coordinates lie within the corresponding polygons. Recording spans all 366 calendar days in each county at least somewhere, but site coverage is unequal: for 1-hour records Harris sites range from 68 to 365 days, while Travis sites have 353–366 days. Thus treating every row as a geographic replicate, or allowing monitor uptime to determine county weights, is not a sound county comparison. The 1-hour series has 3,243 Harris and 1,082 Travis records and one record per site-day. Co-located POCs are channels, not separate sites; the analysis collapses them within site-day where needed.

## Sensitivity and inference
With all 10 Harris sites included (including the 68-day site), equal-site means are 10.560 vs 10.053, difference **0.506**. A separately analyzed `24-HR BLK AVG` series gives 10.448 vs 9.993 under the completeness rule (difference **0.455**); it supports the same direction. The median site means and site-day pooled means also put Harris modestly higher. By contrast, raw pooled records across durations/POCs give 10.474 vs 10.028; that mixes measurement-duration categories and implicitly weights record frequency, so it is descriptive only. `24 HOUR` records occur in Harris but not Travis and cannot support a matched-duration comparison.

The defensible geographic inference is limited: **the recorded 2024 daily PM2.5 average at the monitored locations was modestly higher on average in the sampled Harris sites than in the sampled Travis sites, robust to these weighting/duration sensitivities.** Site means vary substantially, and there are only 3 Travis sites. This does not establish that county-wide ambient concentrations, every neighborhood, or residents' exposures were higher in Harris. `results.csv` contains county summaries, contrasts, and site-level means; `analysis.py` reproduces them from the read-only inputs.
'''
(w/'decision_note.md').write_text(note)
# compact inspectable task record
state={"objective":"Scientifically defensible comparison of recorded 2024 daily PM2.5 in Harris vs Travis County, TX, accounting for monitor locations and observation frequency.",
"definitions":{"geography":"TX FIPS 48201 Harris; 48453 Travis; monitor site is site_num within county/state, not daily record or POC.","period":"Local date 2024-01-01 through 2024-12-31 (366 calendar days).","measurement":"pm25_daily_mean, source units Micrograms/cubic meter (LC); sample_duration kept separate."},
"inputs":[{"path":"AGENT_DATA_DIR/pm25_daily.csv","observed":"2024 target rows inspected","size_bytes":25798705,"provenance":"user-provided local input, read-only"},{"path":"AGENT_DATA_DIR/counties.geojson","provenance":"user-provided local input, read-only; verified county names and site point containment"}],
"method":"Within each duration type, collapse POC records per physical site-date, average dates within each site, then equal-weight physical-site annual means. Primary sensitivity eligibility: >=300 site-days and >=10 distinct months. Compare all-site equal-site, site-day pooled, median site means, separate 24-HR BLK AVG; do not pool durations.",
"artifacts":["results.csv","decision_note.md","analysis.py"],
"verified_evidence":{"target_rows":9029,"harris_sites":10,"travis_sites":3,"calendar_days_with_any_records_each":366,"all_site_coordinates_within_county_polygon":True,"missing_pm25":0,"negative_pm25":0,"multiple_poc_site_duration_date_rows":44,"primary_1_hour_equal_site_eligible":{"Harris_mean":10.584544,"Harris_sites":9,"Travis_mean":10.053091,"Travis_sites":3,"difference":0.531453},"24hr_block_eligible":{"Harris_mean":10.448078,"Travis_mean":9.993448,"difference":0.454630},"24_hour_has_no_Travis_records":True},
"assumptions_and_limits":["Equal site weighting describes monitored sites, not spatial/population representativeness.","The >=300-day and >=10-month eligibility cutoff is a transparent analyst rule, not a claim of a regulatory standard.","Daily station values are not independent geographic replicates; no population exposure or county-wide estimation supported.","Only local supplied inputs used; no external monitoring metadata assessed."],
"validation":{"script_executed_successfully":True,"csv_created":True,"note_word_limit":400,"next_action":"Final artifact and word-count validation"}}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('note words',len(note.split()))
