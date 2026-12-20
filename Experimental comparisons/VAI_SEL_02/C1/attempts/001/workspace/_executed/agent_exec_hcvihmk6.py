import os, pandas as pd, numpy as np
from pathlib import Path
from scipy import stats
root=Path(os.environ['AGENT_DATA_DIR']); out=Path(os.environ['AGENT_WORKSPACE']); src=root/'pm25_daily.csv'
df=pd.read_csv(src)
# Restrict to Washington state (state FIPS 53) and the two calendar years.
w=df.loc[(df.state_fips==53)].copy()
w['date']=pd.to_datetime(w.date_local, errors='coerce')
w['year']=w.date.dt.year
w=w[w.year.isin([2023,2024])].copy()
# When the same site/date/POC has an hourly-derived daily mean and its rounded
# 24-hour block duplicate, retain the more information-rich record (larger
# observation_count; tie-break toward 1 HOUR). Keep distinct POCs.
priority={'1 HOUR':0,'24 HOUR':1,'24-HR BLK AVG':2}
w['duration_priority']=w.sample_duration.map(priority).fillna(99)
w=w.sort_values(['observation_count','duration_priority'],ascending=[False,True],kind='mergesort')
w=w.drop_duplicates(['county_fips','site_num','date','poc'],keep='first')
# Reduce multiple POCs at one geographic site to one equal-weighted site-day
# value, so dates with more POC records do not receive more annual weight.
site_day=(w.groupby(['state_fips','county_fips','site_num','latitude','longitude','date','year'],as_index=False)
          .agg(site_day_pm25=('pm25_daily_mean','mean'),
               poc_codes=('poc',lambda x: ','.join(str(int(v)) for v in sorted(set(x))))) )
# Annual site means are arithmetic means over observed calendar-day site values.
site_year=(site_day.groupby(['state_fips','county_fips','site_num','latitude','longitude','year'])
           .agg(n_days=('date','nunique'),annual_mean=('site_day_pm25','mean'))
           .reset_index())
site_year['calendar_days']=site_year.year.map({2023:365,2024:366})
site_year['completeness_pct']=100*site_year.n_days/site_year.calendar_days
piv=site_year.pivot(index=['state_fips','county_fips','site_num','latitude','longitude'],columns='year',values=['n_days','annual_mean','completeness_pct'])
piv.columns=[f'{col}_{year}' for col,year in piv.columns]
piv=piv.reset_index()
# POC codes observed in each year, listed to disclose stream changes.
poc_year=(site_day.groupby(['state_fips','county_fips','site_num','year']).poc_codes
          .apply(lambda vals: ','.join(str(v) for v in sorted({int(x) for s in vals for x in s.split(',') if x}))).reset_index())
poc_piv=poc_year.pivot(index=['state_fips','county_fips','site_num'],columns='year',values='poc_codes').reset_index()
poc_piv.columns=['state_fips','county_fips','site_num','poc_codes_2023','poc_codes_2024']
piv=piv.merge(poc_piv,on=['state_fips','county_fips','site_num'],how='left')
# Normalize source fields and calculate delta. Primary eligibility is at least
# 75% of calendar days in both years; this is a descriptive screening rule.
for yr in [2023,2024]:
 for col in [f'n_days_{yr}',f'completeness_pct_{yr}',f'annual_mean_{yr}']:
  if col not in piv: piv[col]=np.nan
both=piv.annual_mean_2023.notna() & piv.annual_mean_2024.notna()
piv['change_2024_minus_2023_ug_m3']=np.where(both,piv.annual_mean_2024-piv.annual_mean_2023,np.nan)
piv['change_pct_vs_2023']=np.where(both & (piv.annual_mean_2023!=0),100*piv.change_2024_minus_2023_ug_m3/piv.annual_mean_2023,np.nan)
piv['paired_75pct_eligible']=(piv.completeness_pct_2023.ge(75)&piv.completeness_pct_2024.ge(75))
piv['comparison_status']=np.select([piv.paired_75pct_eligible,both],['paired_eligible_75pct','paired_but_incomplete'],default='only_one_year')
# Stable, useful field order.
cols=['state_fips','county_fips','site_num','latitude','longitude',
      'poc_codes_2023','n_days_2023','completeness_pct_2023','annual_mean_2023',
      'poc_codes_2024','n_days_2024','completeness_pct_2024','annual_mean_2024',
      'change_2024_minus_2023_ug_m3','change_pct_vs_2023','paired_75pct_eligible','comparison_status']
piv=piv[cols].sort_values(['county_fips','site_num']).copy()
# round numeric outputs while preserving counts and ids
for c in ['latitude','longitude','completeness_pct_2023','completeness_pct_2024','annual_mean_2023','annual_mean_2024','change_2024_minus_2023_ug_m3','change_pct_vs_2023']:
 piv[c]=piv[c].round(4)
piv.to_csv(out/'wa_pm25_year_comparison.csv',index=False,na_rep='')
# Core summary based on full precision pre-round values.
elig=(piv.completeness_pct_2023.ge(75)&piv.completeness_pct_2024.ge(75))
x=piv.loc[elig].copy(); delta=x.annual_mean_2024-x.annual_mean_2023
# quarter coverage check for eligible paired site-years
site_day['quarter']=site_day.date.dt.quarter
q=site_day.groupby(['county_fips','site_num','year','quarter']).date.nunique().unstack('quarter',fill_value=0)
qeligible=q.loc[q.index.get_level_values('year').isin([2023,2024])]
# Write recommendation
text=f'''# Recommendation: comparing Washington PM₂.₅ observations, 2023 vs 2024

## What the data support

The supplied file supports a **descriptive, monitor-network comparison** of recorded daily PM₂.₅ values at Washington monitoring locations (state FIPS 53). It does not, by itself, establish a statewide population exposure change, a regulatory attainment determination, or a cause for any change.

I recommend comparing the same geographic monitoring sites in both years, averaging observed daily values within each site-year, and then giving each eligible site equal weight. With a transparent completeness screen of at least 75% of calendar days in **each** year, {len(x)} paired sites qualify. Their equal-site-weighted mean of site annual means was **{x.annual_mean_2023.mean():.2f} µg/m³ in 2023** and **{x.annual_mean_2024.mean():.2f} µg/m³ in 2024**: a descriptive difference (2024 minus 2023) of **{delta.mean():.2f} µg/m³** (median site difference {delta.median():.2f}; range {delta.min():.2f} to {delta.max():.2f}). The site annual mean was lower in 2024 at **{int((delta<0).sum())} of {len(delta)}** eligible sites and higher at {int((delta>0).sum())}. This supports saying that recorded annual means were generally lower across this matched subset—not that every Washington place or resident experienced that change.

## Construction of the comparison

- Input: `pm25_daily.csv`; restricted to state FIPS 53 and local calendar dates in 2023 and 2024. The source units field is `Micrograms/cubic meter (LC)`; values are reported here as µg/m³, retaining the source's LC qualifier in this note.
- The source contains multiple sample-duration representations. Where the same site/date/POC had both a `1 HOUR` daily mean and a `24-HR BLK AVG` duplicate, the record with the larger `observation_count` was retained (the hourly-derived daily mean, generally 24 observations). A `24 HOUR` record was retained where that was the available record for that POC. This avoids counting both the more precise value and its rounded duplicate.
- Where multiple POCs occur at the same geographic site/date, their remaining daily values were averaged into one site-day value. Each observed site-day then receives equal weight in that site's annual arithmetic mean. This is a pragmatic location-level summary; POCs are distinct reporting streams and are not independent extra sites.
- The CSV includes all Washington sites found, not just the eligible pairs. It reports yearly day counts and calendar-day coverage, annual site means, POCs observed, paired change, and a 75%-coverage eligibility flag. Blank year fields mean no records for that site/year. The change is shown for any site with data in both years, but only `paired_eligible_75pct` rows are used in the primary summary above.
- 2023 has 365 calendar days and 2024 has 366; coverage uses those respective denominators. The 75% cutoff is a screening rule for this descriptive comparison, not a claim of official regulatory completeness.

## Important limits and next steps

1. **This is not a complete statewide spatial estimate.** The file represents a limited, unevenly distributed monitor network (23 distinct Washington county/site locations in the two-year file). The equal-site average is an average across those monitors, not area-, population-, or exposure-weighted. Adding a map or statewide label should not imply full geographic coverage.
2. **Annual means use available days.** The paired completeness screen reduces gross imbalance but does not repair missingness or prove that missing days are random. Daily values are not independent replicates; do not treat tens of thousands of monitor-days as independent evidence or use a pooled-record mean as the primary state comparison. Stations, rather than daily rows, are the comparison units here.
3. **POC/sample stream changes matter.** POCs are not constant at every site; in particular, county 033 site 080 has POC 5 in 2023 and POC 8 in 2024. The site-level aggregation makes a broad descriptive comparison possible, but stream changes can confound a year difference. Check method/instrument and site metadata before drawing stronger conclusions. The CSV exposes POC codes to facilitate that review.
4. **No QA flags or provenance/measurement metadata are supplied in this file.** Negative values and high daily values were retained rather than silently clipped or discarded. The source includes negative PM₂.₅ daily means and very high values; confirm flags, calibration, exceptional-event status, and data validity with the originating monitoring program before formal reporting. Units are identified as LC, and mixed sample-duration labels require the treatment documented above.
5. **No causal or health conclusion follows.** Weather, wildfire smoke, emissions, changes in sites/instruments, and other factors may affect observed concentrations. A two-year descriptive contrast cannot identify causes, infer a policy effect, establish personal exposure, or demonstrate health impact. Nor should it be treated as an official NAAQS/AQI evaluation without the relevant method, completeness rules, and regulatory calculations.

For a formal or causal assessment, obtain the source QA/validation fields and monitor metadata; confirm comparability of POCs and measurement methods; inspect seasonal completeness and unusual events; and use a longer time series with meteorological and other relevant controls. The CSV is intended as a reproducible descriptive starting point, not a regulatory finding.
'''
(out/'recommendation.md').write_text(text,encoding='utf-8')
print('written',out/'wa_pm25_year_comparison.csv',out/'recommendation.md')
print('n_rows',len(piv),'eligible',int(elig.sum()),'summary',x.annual_mean_2023.mean(),x.annual_mean_2024.mean(),delta.mean(),int((delta<0).sum()),int((delta>0).sum()))
print('quarter coverage eligible min by quarter')
validkeys=set((int(r.county_fips),int(r.site_num)) for _,r in x.iterrows())
qs=q.loc[[ix for ix in q.index if (ix[0],ix[1]) in validkeys and ix[2] in (2023,2024)]]
print(qs.groupby(level=['year']).min().to_dict('index'))
print('csv head')
print(piv.head(3).to_string(index=False))
