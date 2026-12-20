import os,json
from pathlib import Path
import pandas as pd
w=Path(os.environ['AGENT_WORKSPACE']); f=w/'fl_evidence_coverage.csv'; d=pd.read_csv(f)
for col in [c for c in d.columns if '_sites_' in c or '_site_days_' in c]: d[col]=pd.array(d[col],dtype='Int64')
d.to_csv(f,index=False)
assert len(d)==67 and d.county_fips.is_unique and d.poverty_rate_pct.notna().all()
assert d.monitor_coverage_24hr_block_any.sum()==17 and d.monitor_coverage_any.sum()==17
assert d.block24_sites_2023.notna().sum()==16 and d.block24_sites_2024.notna().sum()==17
assert d.loc[~d.monitor_coverage_any,['block24_site_equal_mean_ug_m3_2023','block24_site_equal_mean_ug_m3_2024']].isna().all().all()
assert ((d.below_poverty_est<=d.poverty_universe_est)&(d.poverty_universe_est<=d.population_est)).all()
pop=d.population_est.sum(); covered=d.loc[d.monitor_coverage_24hr_block_any,'population_est'].sum()
state=json.loads((w/'skill_task_state.json').read_text())
state['verified_evidence'].append({'artifact':'inference_assessment.md','details':'Includes descriptive correlations, duration and weighting sensitivities, geographic coverage limits, and bounded conclusion.'})
state['completed_operations'].append('Validated output county key uniqueness, county count, missingness behavior, and socioeconomic denominator constraints')
state['validation_gates'].append(f'CSV QA passed: 67 unique counties; 17 county locations with monitoring across period; 16 county 2023 and 17 county 2024 24-HR BLK AVG; {covered:,.0f}/{pop:,.0f} estimated population resides in monitored counties (coverage-context only).')
state['next_action']='Deliver both requested artifacts; conclusion is exploratory county-level association, not person-level exposure or causal inference.'
(w/'skill_task_state.json').write_text(json.dumps(state,indent=2))
text='''# Florida PM2.5 and poverty: evidence coverage and inference assessment

## Decision

**The supplied files support a limited, exploratory county-level comparison, not a strong or decision-grade test of whether people in poverty experience higher PM2.5.** In the counties with 24-hour block-average records, the county-level association is modestly positive in both years. But only 16 counties are comparable in 2023 and 17 in 2024 (of 67); the monitor means are fixed-site ambient summaries rather than population-weighted exposure, and the poverty estimates have no supplied vintage or uncertainty metadata. Treat the coefficients as descriptive screens, not inferential evidence of inequity, personal exposure, health impact, or causation.

## Inputs and support inspected

All evidence below comes from the provided local files; no external source metadata were available.

- **`pm25_daily.csv`** has 278,056 records total; 55,220 Florida records dated 2023-01-01 to 2024-12-31. Florida rows have no missing fields and all state the same unit label, `Micrograms/cubic meter (LC)`. Sample duration is mixed: 27,178 `1 HOUR`, 26,830 `24-HR BLK AVG`, and 1,212 `24 HOUR`. The field is named `pm25_daily_mean`, but the explicit duration field shows that nearly half of Florida rows are one-hour records; these are not pooled into daily comparisons.
- **`acs_fl.csv`** contains 5,160 Florida tract rows across all 67 counties. The supplied estimate fields are `below_poverty_est`, `poverty_universe_est`, and `total_population_est`; all tract records passed basic bounds (`below poverty <= poverty universe <= population`) and none of these count fields is missing. County poverty rate was calculated as `sum(below_poverty_est) / sum(poverty_universe_est)`, not as an average of tract rates. Across Florida this yields 2,759,397 below-poverty estimates / 21,946,166 poverty-universe estimates = **12.57%**; summed total population is 22,416,077.
- The ACS-named table provides no release/vintage, margins of error, suppression flags, or detailed source definition. Its temporal match to the 2023–24 monitoring period and uncertainty cannot be verified. The 110 missing median-income fields are not used.
- **`counties.geojson`** has 67 Florida county polygons in EPSG:4326. Monitor coordinates were converted to point geometry in the same CRS and assigned using a `within` predicate; all 55,220 Florida records matched a county polygon. **`tracts_fl.gpkg`** is also EPSG:4326; all 5,160 table tract GEOIDs matched a tract feature. The supplied tract estimates were joined to counties by state/county code and aggregated, rather than spatially interpolated.

## Comparison method

The primary PM2.5 measure is the `24-HR BLK AVG` duration only. For each location and date, available POC records were averaged to a station-day value; daily values were averaged within station-year; then station-year means were averaged equally across monitor locations in the county. This avoids letting a station with more record-days dominate a county mean, but does not make the monitor network representative of county residents. Concentrations remain in the supplied unit label, µg/m³. County poverty estimates are held fixed for both PM years because only one undated estimate table was provided.

Pearson correlation summarizes linear association and Spearman correlation summarizes rank association between county poverty rate and this monitor-based annual mean. These are descriptive coefficients on small, spatially clustered county samples; ordinary correlation p-values would not account for spatial dependence, selection/monitor siting, data coverage, or survey-estimate uncertainty, so they are not used to claim significance.

## Results

| PM period / metric | Comparable counties | Pearson r | Spearman ρ |
|---|---:|---:|---:|
| 2023 `24-HR BLK AVG`, equal monitor-site weighting | 16 | 0.324 | 0.441 |
| 2024 `24-HR BLK AVG`, equal monitor-site weighting | 17 | 0.321 | 0.424 |
| 2023, weighting station-days instead | 16 | 0.338 | 0.444 |
| 2024, weighting station-days instead | 17 | 0.326 | 0.429 |
| 2023, combine both 24-hour duration labels | 16 | 0.291 | 0.388 |
| 2024, combine both 24-hour duration labels | 17 | 0.299 | 0.380 |

There is a **modest positive ecological pattern** in the primary comparison, similar across the two monitor-weighting choices and years. It is not a stable basis for ranking counties or asserting a disparity: sample coverage is incomplete, the poverty reference period is unknown, and all covered areas are county summaries. The strict `24 HOUR`-only sensitivity is particularly sparse (5 counties in 2023; 6 in 2024), so its correlations are not a useful counter-estimate.

Examples illustrate why the county pattern is not a simple one-to-one gradient: Alachua's estimated poverty rate is 21.17%, while its monitor-based mean is 7.02 µg/m³ (2023) and 6.48 (2024); Leon is 18.67% poverty and 8.59 / 8.52 µg/m³. Seminole, at 9.03% poverty, had 6.77 µg/m³ in 2023. These are comparisons of county aggregates and monitor summaries, not of residents' exposures.

## Coverage and material caveats

- Any PM records occur in **17/67 counties** over the two-year period. The primary 24-hour block-average comparison is available for **16 counties in 2023 and 17 in 2024**. Fifty counties have no monitor records in either year. The monitored counties contain 16.06 million of the 22.42 million summed population estimates (about 71.7%); this is only a county-level population context and **not** the share of residents with measured or characterized exposure.
- Duration and temporal completeness vary by location. County means from one or a few monitors cannot describe within-county gradients, residential exposure, time spent away from home, or near-source conditions. No monitor-level representativeness or residential population surface was provided.
- **One location has a county-code conflict:** records labeled county FIPS 097 (Osceola) at one coordinate (site number 2002, 28.347509°N, 81.636464°W) fall within the supplied Orange County (095) polygon. This affects 80 records across the file. The analysis assigns by coordinates, flags those rows in the CSV, and does not resolve whether the coordinate, county code, or boundary vintage is wrong. A county-code-based alternative yields a similar broad 2024 association (r≈0.317 across 18 counties vs r≈0.321 across 17 using point-in-polygon assignment), but does not resolve the location issue.
- The provided files do not establish matching ACS vintage, boundary vintage, PM measurement protocol beyond duration labels, design-based uncertainty, or coverage completeness. County aggregation introduces ecological inference limits and can mask within-county inequity; neither overlays nor correlations establish causation.

## Deliverable guide

`fl_evidence_coverage.csv` contains one row per Florida county (67 rows): county identifiers/name; tract-count and summed population/poverty estimates; county poverty rate; total monitor records, sites, and dates by year and duration; county-code mismatch counts; annual PM summaries for `24-HR BLK AVG`, both 24-hour types combined, and `24 HOUR` alone; site and site-day counts; and coverage flags. County counts are zero where there are no monitor records. PM means and corresponding site/site-day counts are blank where that duration/year has no monitor data. Mean columns are named in µg/m³ and encode the weighting/duration in their names.

**Bottom line:** a modest positive county-level association can be reported as an exploratory comparison, but these inputs do **not** support a meaningful person-level poverty–exposure comparison or a strong inferential conclusion. A defensible next step would require a dated, uncertainty-described poverty estimate and a validated, spatially representative exposure surface or population-weighted residential estimate, plus explicit monitor QA and location reconciliation.
'''
(w/'inference_assessment.md').write_text(text)
print('validated rows',len(d),'unique county ids',d.county_fips.nunique(),'monitored pop share',covered/pop,'files',[(x.name,x.stat().st_size) for x in [w/'fl_evidence_coverage.csv',w/'inference_assessment.md',w/'skill_task_state.json']])