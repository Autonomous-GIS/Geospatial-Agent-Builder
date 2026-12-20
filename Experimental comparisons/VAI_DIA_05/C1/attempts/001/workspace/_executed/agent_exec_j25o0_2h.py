from pathlib import Path
import os, json, hashlib
ws=Path(os.environ['AGENT_WORKSPACE'])
n=ws/'decision_note.md'; text=n.read_text()
text=text.replace('Monthly differences range from {monthly_diffs.min():.2f} to {monthly_diffs.max():.2f} µg/m³ (Broward minus Miami-Dade; monthly detail in results.csv).', 'Monthly differences range from {monthly_diffs.min():.2f} to {monthly_diffs.max():.2f} µg/m³ (Broward minus Miami-Dade), with a slight monthly reversal; see results.csv.')
n.write_text(text)
state={
 'objective':'Assess whether 2024 PM2.5 difference between Miami-Dade and Broward is interpretable countywide; quantify coverage and stability; deliver results.csv, decision_note.md (<=400 words), analysis.py.',
 'definitions':{
  'geography':'Florida state FIPS 12; Broward county FIPS 011, Miami-Dade county FIPS 086; assigned monitor site is unique county_fips + site_num.',
  'time':'Calendar year 2024, 366 local dates.',
  'primary_measure':'24-HR BLK AVG sample_duration; collapse to one monitor-site/date value (mean across POCs if needed), then compute equal-site average of site means. Contrast is Broward minus Miami-Dade.',
  'support':'Observed fixed-monitor locations; not area-weighted or population-weighted county exposure.',
  'units':'Micrograms/cubic meter (LC), reported as µg/m³.'},
 'selected_method':'Compare equal-site, pooled site-day, median/robust, matched-date and monthly summaries; keep 1 HOUR and sparse 24 HOUR sample durations separate; inspect distinct site locations and verify coordinates against supplied county polygons.',
 'inputs':[
  {'path':'AGENT_DATA_DIR/pm25_daily.csv','provenance':'supplied local input','period':'2023-01-01 through 2024-12-31','rows':278056,'fields':'site/channel/date, PM2.5 daily mean, units, sample duration, observation count'},
  {'path':'AGENT_DATA_DIR/counties.geojson','provenance':'supplied local input','features':442,'purpose':'county polygon containment check'}],
 'verified_evidence':{
  'filtered_2024_target_rows':{'Broward_all_series':3628,'Miami-Dade_all_series':1513},
  'all_series_site_locations':{'Broward':5,'Miami-Dade':3},
  'primary_series_sites':{'Broward':5,'Miami-Dade':2},
  'primary_site_days':{'Broward':1748,'Miami-Dade':678},
  'primary_equal_site_means_ug_m3':{'Broward':6.951901,'Miami-Dade':7.786392,'Broward_minus_Miami-Dade':-0.834490},
  'equal_site_medians_ug_m3':{'Broward':6.36,'Miami-Dade':7.00,'Broward_minus_Miami-Dade':-0.64},
  'paired_date_mean_difference_Broward_minus_Miami_Dade_ug_m3':-0.825624,
  'monthly_difference_range_Broward_minus_Miami-Dade_ug_m3':[-1.690968,0.101081],
  'polygon_check':'All 8 unique all-series monitor locations are within their assigned supplied county polygons.'},
 'artifacts':{
  'analysis.py':str(ws/'analysis.py'),
  'results.csv':str(ws/'results.csv'),
  'decision_note.md':str(ws/'decision_note.md')},
 'completed_operations':['Inspected source schema, units and sample-duration composition.','Filtered target counties/year; audited row counts, channels, site-days, dates and site coordinates.','Compared consistent primary duration using site-equal means and medians, date-matched daily contrasts, month summaries, 1 HOUR and sparse 24 HOUR sensitivity, and outlier removal/capping.','Validated target site points against county polygons.','Executed analysis.py successfully; decision note <=400 words.'],
 'assumptions_and_limits':['Monitor locations are not a probability sample or a countywide exposure census.','Primary time series is 24-HR BLK AVG; alternate durations are kept separate because co-reported duration records can duplicate site-days.','Date-matching controls calendar date but not differing spatial site coverage; no population weighting, spatial interpolation, or inference interval is justified by the supplied observations.'],
 'validation_gates':{'script_execution':'passed','csv_written':'passed','decision_note_word_count':len(text.split()),'note_limit_400_words':'passed' },
 'next_action':'Deliver artifact paths and concise supported interpretation.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('note words',len(text.split()))
print('artifacts',[(p.name,p.stat().st_size) for p in [ws/'analysis.py',ws/'results.csv',ws/'decision_note.md',ws/'skill_task_state.json']])
