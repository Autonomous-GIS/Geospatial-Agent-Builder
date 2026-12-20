import os,json,pandas as pd
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE']); D=Path(os.environ['AGENT_DATA_DIR'])
r=pd.read_csv(W/'results.csv'); note=(W/'decision_note.md').read_text()
assert len(r)==39 and r.peak_rank.notna().sum()==12 and r.typical_rank.notna().sum()==12
assert r.loc[r.peak_rank.notna(),'peak_rank'].nunique()==12
assert r.loc[r.typical_rank.notna(),'typical_rank'].nunique()==12
assert r.loc[r.monitor_status.eq('no 2024 monitor data in input'),'peak_rank'].isna().all()
assert len(note.split())<=400
print('gates passed: county count',len(r),'monitored',r.peak_rank.notna().sum(),'note words',len(note.split()))
state={
 'objective':'Determine whether Washington county 2024 PM2.5 rankings agree for extreme daily monitored concentrations versus typical monitored concentrations; assess monitoring support and valid interpretation.',
 'definitions':{
   'geography':'All 39 Washington counties identified from supplied counties.geojson; Washington state FIPS 53.',
   'time':'Local calendar year 2024.',
   'concentration':'pm25_daily_mean in supplied records; all observed Washington 2024 rows use Micrograms/cubic meter (LC).',
   'physical_site':'state_fips + county_fips + site_num; POC is treated as series, not a separate geographic monitor.',
   'site_day':'Average available records within each POC/site/date, then mean across POCs; site-day gets one daily value.',
   'peak_ranking':'County maximum site-day value, ranked descending.',
   'typical_ranking':'Equal-weight mean of each physical site\'s 2024 mean site-day concentration, ranked descending.',
   'sensitivity':'Pooled site-day county mean/rank is also output; this weights sites by their observed number of valid days.'
 },
 'selected_method':'Filter 2024 Washington observations, collapse duration-specific duplicate summaries within site-POC-date then across POCs to unique physical site-days; compute county max and equal-site annual mean; report pooled-site-day alternative and monitor support.',
 'inputs':[
  {'path':str(D/'pm25_daily.csv'),'provenance':'Task-provided read-only input','period_used':'2024-01-01 through 2024-12-31 local date','units':'Micrograms/cubic meter (LC)','observed_rows_used':15770},
  {'path':str(D/'counties.geojson'),'provenance':'Task-provided read-only county geography','use':'Washington county names/codes; 39 counties'}
 ],
 'verified_evidence_and_artifacts':[
  {'path':str(W/'analysis.py'),'type':'reproducible analysis script'},
  {'path':str(W/'results.csv'),'type':'39-county table; 12 monitored counties and 27 with no 2024 data in input'},
  {'path':str(W/'decision_note.md'),'type':'318-word interpretation note'}
 ],
 'completed_operations':['Validated input schema and state/date filtering.','Collapsed paired sample-duration records to one site-day without counting rows as monitors.','Computed maxima, equal-site typical means, pooled site-day sensitivity, rankings and site/date support.','Compared rank agreement and generated requested deliverables.','Re-ran analysis.py and independently checked output row counts, monitored ranking completeness, null ranks for unsupported counties, and note word limit.'],
 'key_verified_results':{'monitored_counties':12,'unmonitored_counties':27,'physical_sites':22,'raw_2024_rows':15770,'physical_site_days':7488,'spearman_peak_vs_typical':0.7202797202797203,'top_three_overlap':2,'largest_support_sensitivity':'Okanogan: equal-site typical rank 3 vs pooled site-day rank 1; two sites with 77 and 353 valid days'},
 'unresolved_assumptions':['Equal site weighting is selected as the primary typical measure to avoid frequency-dominance, but it is not uniquely correct for a countywide estimand; alternative pooled-day result is supplied.','Available observed days are not adjusted for missing dates or monitor siting; no population exposure inference is supported.','Multiple duration summaries within a POC/date are averaged because input contains paired representations; not treated as independent monitors.'],
 'validation_gates':{'39_WA_counties_present':True,'only_12_counties_ranked_with_observations':True,'rank_completeness_for_monitored_counties':True,'unsupported_counties_ranks_null':True,'peak_value_crosschecked_against_site_day':True,'note_under_400_words':True,'analysis_script_rerun_successfully':True},
 'next_action':'Deliver results.csv, decision_note.md and analysis.py; no further analysis required.'
}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('state saved',W/'skill_task_state.json')