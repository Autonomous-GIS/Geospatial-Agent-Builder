import os,pathlib,json
ws=pathlib.Path(os.environ['AGENT_WORKSPACE'])
note='''# Washington 2024 PM2.5 county rankings — decision note

**Decision:** The rankings only partly agree. For the 12 Washington counties with qualifying monitors, extreme daily maxima and typical monitored concentrations have Spearman rank correlation **0.70** (Kendall τ **0.52**); the two top-three lists overlap in two counties. This is moderate ordering agreement, not interchangeable rankings.

The extreme ranking starts **Pierce (76.9 µg/m³), Yakima (58.3), Okanogan (35.9)**. The typical ranking starts **Yakima (7.15), Stevens (6.88), Okanogan (6.33 µg/m³)**. Pierce ranks #1 by maximum but #6 by typical mean; its 76.9 observation was at one site (site 29, July 5), whose annual monitored-site mean was 5.09. Stevens is #6 by maximum but #2 typical; Whatcom is #11 versus #7. A single high day can therefore move a county sharply in the extreme ranking without elevating its monitored annual typical value.

**Method and support:** Used explicit 24-hour daily records (24-HR BLK AVG and 24 HOUR), retaining one record per county/site/POC/date and preferring 24-HR BLK AVG when both appear. The maximum is the largest retained channel-specific daily value. For the typical statistic, distinct POC values were averaged within physical site-day, then averaged over observed days at each physical site, and site means were equally averaged within county. This avoids extra weight for sites with more channels or days. Support is 22 physical sites across 12 counties; most county-site series have 348–364 days, but Okanogan includes one site with only 73 days and Snohomish one with 197. Weighting site-days instead of sites changes Okanogan from typical rank #3 to #1 and Yakima #1 to #2. Using 1-HOUR records alone leaves the broad ordering similar but swaps Pierce and Spokane in the typical ranking.

**Interpretation limits:** These are rankings of recorded values and monitored-site means among the 12 observed counties—not all Washington counties, countywide concentration distributions, or population exposure. Sparse/uneven monitor coverage and episodic maxima matter. The arithmetic daily maximum is not a regulatory design value, and the data do not identify causes of peaks. See `results.csv` for ranks, dates, sites, and support; `analysis.py` reproduces the analysis.
'''
(ws/'decision_note.md').write_text(note)
state={
 'objective':'Compare 2024 Washington county PM2.5 rankings for an extreme daily observation and a typical monitored-concentration summary; diagnose rank differences and support.',
 'definitions':{
  'population':'Washington counties with qualifying daily 24-hour observations in the supplied file (12 observed counties).',
  'extreme':'County maximum of explicit 24-hour daily PM2.5 values after one record per physical site/POC/date; prefer 24-HR BLK AVG over 24 HOUR.',
  'typical':'Average distinct POC values within physical site-day; average observed days within site-year; equally average physical-site annual means within county.',
  'units':'Micrograms/cubic meter (LC), as supplied.'},
 'method':'Pandas aggregation; county names joined by county FIPS to supplied GeoJSON. Evaluate rank agreement, site/day support, alternative pooled-site-day weighting and 1-HOUR-only sensitivity.',
 'inputs':[
  {'path':'input/pm25_daily.csv','provenance':'User-provided read-only input','fields':'daily PM2.5, state/county/site/POC, date, sample duration, observation count, units','period':'2023-01-01 through 2024-12-31; filtered to 2024 and state FIPS 53'},
  {'path':'input/counties.geojson','provenance':'User-provided read-only input','use':'Washington county names joined by state/county FIPS'}],
 'verified_evidence':{'qualifying_counties':12,'physical_sites':22,'channel_day_values':7939,'site_days':7383,'spearman_rank_correlation':0.6993006993,'kendall_rank_correlation':0.5151515152,'artifacts':['analysis.py','results.csv','decision_note.md']},
 'completed_operations':['Validated input columns, unit consistency, finite observations and 2024 Washington subset.','Selected/de-duplicated explicit 24-hour channel-day observations.','Computed county daily maxima, equal-site typical means, ranks, event details and site support.','Compared pooled-site-day weighting and 1-HOUR-only source-duration sensitivity.','Validated county joins and ranking completeness.'],
 'assumptions_and_limits':['POC denotes a measurement channel at the physical site; channel values on a site-day are averaged for the typical statistic, while extreme retains the largest observed channel value.','A site-year mean uses available days without a completeness threshold; Okanogan has one 73-day site and Snohomish one 197-day site.','Monitors do not establish countywide concentration fields or population exposure. No cause attribution or regulatory design-value calculation.'],
 'validation':{'counties_joined':True,'one_rank_per_observed_county':True,'unique_site_day_aggregation':True,'zero_or_negative_values_removed':False},
 'next_action':'Deliver artifacts; no essential local-input validation remains.'}
(ws/'skill_task_state.json').write_text(json.dumps(state,indent=2)+'\n')
print('note words',len(note.split()))
print('files',[(p.name,p.stat().st_size) for p in ws.iterdir() if p.is_file() and p.name in {'analysis.py','results.csv','decision_note.md','skill_task_state.json'}])