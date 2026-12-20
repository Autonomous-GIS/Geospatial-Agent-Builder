import os, pandas as pd, json, py_compile, numpy as np
w=os.environ['AGENT_WORKSPACE']; src=os.environ['AGENT_DATA_DIR']
s=pd.read_csv(os.path.join(w,'site_summary.csv'))
raw=pd.read_csv(os.path.join(src,'pm25_daily.csv'))
a=raw[(raw.state_fips==42)&(raw.county_fips==3)&(pd.to_datetime(raw.date_local).dt.year==2024)]
# independent reconciliation of distinct finite site-days and site-date duplicates
ind=a[np.isfinite(pd.to_numeric(a.pm25_daily_mean,errors='coerce'))].groupby('site_num').date_local.nunique().sort_index()
assert np.array_equal(ind.values,s.set_index('site_num').observed_days.sort_index().values)
assert len(a)==5283 and int(s.observed_days.sum())==2409
assert int(s.raw_observation_records.sum()-s.selected_daily_values.sum())==2874
assert s.expected_calendar_days.eq(366).all() and s.calendar_day_coverage_pct.between(0,100).all()
assert set(s.loc[s.below_75pct_calendar_coverage,'site_num'])=={67,1008}
py_compile.compile(os.path.join(w,'analysis.py'),doraise=True)
note='''# 2024 Allegheny County PM2.5 site summary

**Result.** Eight site numbers have 2024 records (5,283 rows; all 5,283 have finite numeric values). Selected observed-day arithmetic means ranged from 6.05 to 9.11 µg/m³; site-level means, medians, minima and maxima are in `site_summary.csv`. Sites below the requested 75% threshold on the reported calendar-day basis are **67 (113/366; 30.87%)** and **1008 (106/366; 28.96%)**. Other sites have 362–366 observed days (98.91–100%).

**Definitions.** Coverage is unique local calendar dates with at least one finite PM2.5 daily-mean record divided by 366 days in leap year 2024. It is a descriptive calendar-day availability fraction, not schedule-adjusted completeness: the files contain no monitor operating/sampling schedules, QA validity flags, or imputation indicators. Thus the two named sites are below 75% of calendar days, but their scheduled-sample recovery cannot be determined; the sparse records may reflect intermittent sampling. The 75% cutoff is the user's screening threshold, not a verified regulatory criterion.

For concentration summaries, the script retains one value per site-date so overlapping POCs/durations do not over-weight dates: it chooses the row with the greatest `observation_count`, breaking ties by `1 HOUR`, `24-HR BLK AVG`, `24 HOUR`, then lower POC. Statistics are unweighted summaries of these selected reported daily means, not a regulatory annual design value. All supplied values share units `Micrograms/cubic meter (LC)`; numeric validity is not equivalent to source QA validation.

**Reporting suitability.** Suitable for descriptive, clearly qualified summaries of reported concentrations and calendar-day availability. **Not established as suitable for regulatory annual reporting or attainment/compliance determinations**: schedules, QA rules/flags, required period-specific completeness calculations, and regulatory monitor metadata are absent. Even >75% calendar-day coverage does not establish eligibility. Site coordinates from the input were checked against the supplied Allegheny County polygon; all eight fall within it. No representativeness or exposure coverage is inferred.
'''
open(os.path.join(w,'decision_note.md'),'w').write(note)
# factual project record
state={
 'objective':'Prepare a 2024 site-level PM2.5 concentration and annual-coverage summary for Allegheny County, PA; flag sites below 75% and assess reporting suitability.',
 'definitions':{'target':'2024-01-01 through 2024-12-31, local-date records, Allegheny County FIPS 42003','coverage':'unique dates with finite reported pm25_daily_mean / 366 calendar days; explicitly a calendar-day availability proxy because schedules are absent','concentrations':'one selected daily value per site-date; unweighted summary of daily means','threshold':'<75% calendar-day proxy, requested by user, not asserted as regulatory criterion'},
 'method':'Filter PM2.5 daily records by FIPS, year; validate coordinate locations against target county GeoJSON; count unique finite-valued site dates; resolve within-site/date alternatives using highest observation_count, then duration rank and low POC; summarize selected values.',
 'inputs':[{'path':'input/pm25_daily.csv','provenance':'user-provided local input','observed':'278,056 rows; 11 columns; county target 2024 subset 5,283 rows','units':'Micrograms/cubic meter (LC)','time':'date_local; timezone not applicable to date-only field'},{'path':'input/counties.geojson','provenance':'user-provided local input','observed':'Allegheny polygon GEOID 42003; all 8 sites pass point-in-polygon check'}],
 'artifacts':['Workspace/site_summary.csv','Workspace/decision_note.md','Workspace/analysis.py'],
 'completed_operations':['Schema/range inspection','County/year filter','Coordinate polygon check','Finite values, duplicate site-date, POC, duration, units and observation-count audit','CSV summary generated','Independent distinct-date reconciliation and output invariants checked','Python compilation checked'],
 'validation':{'raw_target_rows':5283,'finite_target_rows':5283,'site_count':8,'expected_calendar_days':366,'unique_observed_site_days_total':2409,'alternative_duplicate_rows_not_used_for_concentration_summaries':2874,'below_75_sites':[67,1008],'checks_passed':True},
 'unresolved_assumptions':['No schedule / active dates supplied; calendar days used only as denominator proxy and may understate completeness for scheduled intermittent monitors.','No QA flags or validated data rules; finite numerical values treated as reported observations, not proven QA-valid values.','One selected value per duplicate site-date chosen by observation_count/duration/POC deterministic rule; method identity and instrument equivalence unavailable.','No site name/monitor method/annual reporting rule/representativeness information supplied.'],
 'next_action':'Deliver artifacts; explain that regulatory reporting suitability remains unresolved.'
}
open(os.path.join(w,'skill_task_state.json'),'w').write(json.dumps(state,indent=2))
print('note words:',len(note.split()),'validation OK; artifacts:',[(f,os.path.getsize(os.path.join(w,f))) for f in ['site_summary.csv','decision_note.md','analysis.py','skill_task_state.json']])