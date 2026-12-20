from pathlib import Path
import os, json
w=Path(os.environ['AGENT_WORKSPACE'])
note='''# 2024 Harris–Travis PM2.5 comparison

**Recommendation.** Report the mean of the annual site means from the `24-HR BLK AVG` channel, giving each eligible physical site equal weight. Require at least 75% of 2024 dates (≥275 of 366) at a site. This is a descriptive monitored-network indicator, not a population- or land-area-weighted county mean.

That rule retains 9 Harris sites and all 3 Travis sites; it excludes one Harris site with only 61 observed dates (Oct–Dec), which cannot represent an annual cycle. Equal-site annual means are **10.45 μg/m³ in Harris** and **9.99 μg/m³ in Travis** (Harris − Travis **+0.45**). Plausible alternatives agree on direction: pooled eligible site-days give +0.43 μg/m³; equal-site daily means on the 365 shared dates give +0.48 μg/m³. Using all 24-HR BLK AVG sites, including the partial site, gives +0.42 (record-weighted) or +0.42 (equal-site). Thus the estimated annual network mean is slightly higher in Harris, but the contrast is small and should not be read as a strong or universal difference. The paired daily difference is positive on only about 59% of dates, and site means overlap.

**Do not pool durations.** The separate `1 HOUR` channel also ranks Harris higher (+0.53 under eligible-site weighting), but it is not the same sampling duration. `24 HOUR` has no Travis observations, so it cannot support a county comparison. Results are reported separately in `results.csv`.

**Geographic inference.** The data support only a comparison of recorded conditions at the sampled monitoring sites assigned to these counties. There are 10 Harris versus 3 Travis sites; the Travis sites are clustered around Austin. All 13 coordinates fall inside their source-code county polygons, but this does not make them representative of countywide air or residents. Do not claim countywide ambient exposure or individual exposure. The direction is consistent across the principal weighting choices, but sparse and unequal spatial coverage limits the geographic generalization; no population weighting or uncertainty model is available here.
'''
(w/'decision_note.md').write_text(note)
state={
 'objective':'Compare recorded 2024 PM2.5 in Harris and Travis counties under differing site counts and observation frequencies; recommend a defensible indicator and geographic inference.',
 'definitions':{'county_codes':{'Harris':'Texas FIPS 48201','Travis':'Texas FIPS 48453'},'physical_site':'state_fips + county_fips + site_num; POC is not an independent location','target_year':2024,'primary_channel':'24-HR BLK AVG','annual_site_eligibility':'at least 75% of 366 dates (>=275 sampled days)','units':'Micrograms/cubic meter (LC)'},
 'selected_method':'Keep sample durations separate; collapse multiple POCs to one physical site/date by mean if present; compare eligible-site annual site means with equal site weights, and validate using pooled eligible site-days and site-equal daily means on shared dates.',
 'inputs':[{'path':'AGENT_DATA_DIR/pm25_daily.csv','dates':'2023-2024; analysis filters 2024','fields':'county/site/POC/date/PM2.5 value/units/sample duration','provenance':'user supplied local input'}, {'path':'AGENT_DATA_DIR/counties.geojson','role':'point-in-county geometry QA','provenance':'user supplied local input'}],
 'verified_evidence':{'rows_selected_year_counties_all_durations':9029,'site_days_after_POC_collapse':9007,'site_coordinates_inside_county_polygons':'13/13','primary_channel_site_counts':{'Harris':9,'Travis':3},'primary_eligible_site_days':{'Harris':3065,'Travis':1069},'shared_calendar_dates':365,'target_year_negative_or_zero_values':0},
 'artifacts':['results.csv','decision_note.md','analysis.py'],
 'completed_operations':['Inspected input schema, duration distribution, site/date coverage, POC duplication, units and value range.','Compared record-weighted, equal-site, completeness-filtered and calendar-matched summaries.','Verified all station coordinates fall within geometry corresponding to source county codes.','Reconstructed outputs by executing analysis.py.'],
 'unresolved_assumptions':['The provided extract does not include full AQS instrument/method metadata; sample durations are treated as distinct channels, not interchangeable.','A site-weighted monitor-network summary does not estimate countywide or population-weighted exposure.','75% annual completeness is an explicit analyst eligibility rule, not a claim of regulatory design-value completeness.'],
 'validation_gates':{'units consistent':'pass','primary data support and coverage identified':'pass','POC/site-day duplication addressed':'pass','alternative weighting and matched dates computed':'pass','geographic assignment QA':'pass','countywide inference identifiable':'no; explicitly restricted'},
 'next_action':'Deliver CSV, concise decision note, and reproducible analysis script.'
}
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('note words',len(note.split()),'files',[(p.name,p.stat().st_size) for p in w.iterdir() if p.name in ['analysis.py','results.csv','decision_note.md','skill_task_state.json']])