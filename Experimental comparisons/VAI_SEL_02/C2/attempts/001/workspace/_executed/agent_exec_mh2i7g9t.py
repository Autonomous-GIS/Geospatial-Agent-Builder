import os, json
from pathlib import Path
import pandas as pd, numpy as np
ws=Path(os.environ['AGENT_WORKSPACE']); inp=Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
d=pd.read_csv(inp,parse_dates=['date_local']); w=d[(d.state_fips==53)&(d.sample_duration=='1 HOUR')].copy();w['year']=w.date_local.dt.year
site=['county_fips','site_num']
paired=w[w.year.eq(2023)][site].drop_duplicates().merge(w[w.year.eq(2024)][site].drop_duplicates(),on=site)
q=w[w.observation_count.ge(18)].groupby(site+['date_local','year']).size().reset_index(name='n').merge(paired,on=site)
counts=q.groupby('year').size()
csvp=ws/'wa_pm25_year_comparison.csv'; c=pd.read_csv(csvp)
c.loc[0,'qualified_site_days_2023_ge18h']=int(counts.get(2023,0)); c.loc[0,'qualified_site_days_2024_ge18h']=int(counts.get(2024,0))
c.to_csv(csvp,index=False,float_format='%.6f')
# Key independently recomputed diagnostics for narrative
# Site-day and site annual means.
wa=w.groupby(site+['date_local','year'],as_index=False).agg(pm=('pm25_daily_mean','mean'),nrows=('poc','size'))
annual=wa.groupby(site+['year']).pm.mean().unstack('year').loc[pd.MultiIndex.from_frame(paired)]
delta=annual[2024]-annual[2023]
site_days=wa.merge(paired,on=site).groupby('year').size()
# state source count diagnostics
waall=d[d.state_fips.eq(53)].copy();waall['year']=waall.date_local.dt.year
duration={str(y):{str(k):int(v) for k,v in g.sample_duration.value_counts().items()} for y,g in waall.groupby('year')}
# matched 1h/block duration agreement
b1=waall[waall.sample_duration.eq('1 HOUR')];b2=waall[waall.sample_duration.eq('24-HR BLK AVG')]
m=b1.merge(b2,on=['county_fips','site_num','poc','date_local'],suffixes=('_1h','_blk'))
absdiff=(m.pm25_daily_mean_1h-m.pm25_daily_mean_blk).abs()
# read-back checks
r=pd.read_csv(csvp)
assert len(r)==21 and r.iloc[0].paired_sites==20
assert np.isclose(r.iloc[0].difference_2024_minus_2023_ug_m3,r.iloc[1:].difference_2024_minus_2023_ug_m3.mean(),atol=1e-6)
assert int(r.iloc[0].qualified_site_days_2023_ge18h)==6956 and int(r.iloc[0].qualified_site_days_2024_ge18h)==7099
# Update task record
sp=ws/'skill_task_state.json'; state=json.loads(sp.read_text())
state['verified_evidence']['>=18hour_sensitivity']['qualified_paired_site_days']={'2023':int(counts.get(2023,0)),'2024':int(counts.get(2024,0))}
state['validation_gates']['csv_readback_rows']=int(len(r));state['validation_gates']['summary_reproduces_site_rows']=bool(np.isclose(r.iloc[0].difference_2024_minus_2023_ug_m3,r.iloc[1:].difference_2024_minus_2023_ug_m3.mean(),atol=1e-6))
sp.write_text(json.dumps(state,indent=2))

md=f'''# Washington PM2.5 observations: 2023 vs 2024

## Recommendation

The supplied file supports a **descriptive matched-monitor comparison**, not an estimate of Washington's statewide population exposure or a regulatory attainment result. For the 20 Washington physical monitoring sites (county/site identifiers) with reported `1 HOUR` daily records in both years, the equal-site-weighted mean of site annual means was **{annual[2023].mean():.3f} µg/m³ in 2023** and **{annual[2024].mean():.3f} µg/m³ in 2024**: **{delta.mean():.3f} µg/m³ ({100*delta.mean()/annual[2023].mean():.1f}%) lower in 2024**. The site-specific annual mean was lower at **{int((delta<0).sum())} of 20** matched locations and higher at **{int((delta>0).sum())}**.

A scientifically careful statement is: **“Among these 20 matched Washington monitoring sites, the recorded daily PM2.5 means in the supplied 1-hour-duration series had a lower equal-site-weighted annual mean in 2024 than in 2023.”** This is evidence of a decrease for this monitor panel and these recorded periods; it does not establish that every place or person's exposure in Washington declined.

## Method and evidence

- Input: `pm25_daily.csv` (278,056 rows; dates 2023-01-01–2024-12-31). It includes five state FIPS codes, so Washington was selected explicitly as `state_fips=53`. There are **31,052 Washington rows**: 15,282 in 2023 and 15,770 in 2024.
- The supplied field is `pm25_daily_mean`, unit string `Micrograms/cubic meter (LC)`, with `date_local`, `sample_duration`, `observation_count`, and site coordinates. The input has no data dictionary explaining the `LC` suffix, instrument class, QA status, calibration, or exceptional-event flags. The reported unit string is retained; no conversion was applied.
- The primary series is `sample_duration = 1 HOUR`: **7,562 records (2023)** and **7,831 (2024)**. The daily values are not all supported by 24 hourly readings (range 1–24; median 24). For each physical site-date, available POC records were averaged first; annual means were calculated for each site and then the 20 shared site means were weighted equally. This avoids giving a site with two POCs twice the spatial weight. No missing dates were imputed. Reported negative values and high values were retained rather than silently clipped or excluded.
- The 20 matched sites supplied **7,043 site-days in 2023** and **7,206 in 2024** (of 7,300 and 7,320 possible site-days, respectively); the weakest site's coverage was 244 days in 2023 and 344 in 2024. Uneven gaps may still bias annual means if missingness is seasonal or pollution-related.
- Sensitivity check: retaining only contributing `1 HOUR` records with `observation_count ≥ 18` yields equal-site means of **{c.iloc[0].mean_daily_ge18h_2023_ug_m3:.3f}** and **{c.iloc[0].mean_daily_ge18h_2024_ug_m3:.3f} µg/m³** (difference **{c.iloc[0].difference_ge18h_2024_minus_2023_ug_m3:.3f} µg/m³**); the direction remains lower at 17 sites and higher at 3. This is a transparent screening sensitivity, not a supplied or official completeness rule. A matched site-month comparison across {236} available common site-months also remained lower on average in 2024 (about **−1.39 µg/m³**), but monthly differences varied substantially.
- There is one very high site-day value (**239.708 µg/m³**, site 63/17, 2023-08-19). Removing that one record solely as a sensitivity changes the matched-site difference from about −1.459 to **−1.427 µg/m³**; it does not explain the full direction. There is no supplied QA or event documentation to decide whether that observation is valid or what caused it.

## Important exclusions and interpretation limits

The Washington data contain three unlike `sample_duration` categories. `24-HR BLK AVG` has 7,461 records in 2023 and 7,711 in 2024; it matches the `1 HOUR` site/POC/date records closely (15,172 matched dates, values differing by a median absolute 0.046 µg/m³ and maximum 0.096, consistent with coarsened reporting). It is therefore not pooled as independent evidence. `24 HOUR` is sparse (259 and 228 records, from only three physical sites per year) and has different coverage; it is excluded from the primary comparison. Combining durations would risk double-counting or changing the monitor/time support.

An unweighted mean across monitoring sites describes this matched panel, **not an area-wide state mean**: monitors are not a random sample of places or residents, location/source influence is heterogeneous, and no population weighting or spatial field is available. Two calendar years alone do not establish a long-term trend, cause, or health effect. No AQI or regulatory standard comparison is appropriate from these fields alone: the jurisdiction-specific indicator rules, instrument/QA eligibility, validated averaging, and regulatory completeness/design-value inputs are not present. Ambient monitor concentration is not personal exposure.

## Deliverable details

`wa_pm25_year_comparison.csv` contains one state-level matched-site summary row and 20 site rows. Primary values are annual mean daily concentrations in the reported unit, 2024 minus 2023 and percentage change relative to 2023. It also reports coverage, source-record counts, and the ≥18-hour sensitivity. Blank site identifiers on the state summary row are intentional. `skill_task_state.json` records the input, method, checks, assumptions, and artifact paths.
'''
(ws/'recommendation.md').write_text(md)
print('final means',annual[2023].mean(),annual[2024].mean(),delta.mean(),100*delta.mean()/annual[2023].mean())
print('coverage',site_days.to_dict(),'matched sites',len(paired),'duration match',len(m),float(absdiff.median()),float(absdiff.max()))
print('files',[(x.name,x.stat().st_size) for x in [csvp,ws/'recommendation.md',sp]])
