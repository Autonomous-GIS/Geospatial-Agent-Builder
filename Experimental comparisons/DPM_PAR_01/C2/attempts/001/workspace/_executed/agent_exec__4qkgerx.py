import os,pathlib,pandas as pd,json,hashlib,platform,sys
from datetime import datetime
out=pathlib.Path(os.environ['AGENT_WORKSPACE']); src=pathlib.Path(os.environ['AGENT_DATA_DIR'])/'pm25_daily.csv'
# load and validation
z=pd.read_csv(out/'pa_pm25_analysis.csv')
expected={'strict_24h_like':48066,'24hr_block_average_only':43149,'1hr_daily_mean_only':43739,'24hour_duration_only':4917}
counts=z.groupby('selection_policy').size().to_dict()
assert counts==expected,(counts,expected)
assert z.groupby(['selection_policy','source_row_number']).size().max()==1
assert z['date_local'].str.fullmatch(r'202[34]-\d\d-\d\d').all()
assert set(z.units.unique())=={'Micrograms/cubic meter (LC)'}
assert z.pm25_daily_mean.notna().all()
assert set(z.groupby('selection_policy').sample_duration.unique().index)==set(expected)
# ensure exact expected source row sets for each policy
orig=pd.read_csv(src)
orig['_line']=range(2,len(orig)+2)
for p,durs in {'strict_24h_like':['24-HR BLK AVG','24 HOUR'],'24hr_block_average_only':['24-HR BLK AVG'],'1hr_daily_mean_only':['1 HOUR'],'24hour_duration_only':['24 HOUR']}.items():
 exp=set(orig.loc[(orig.state_fips==42)&orig.date_local.between('2023-01-01','2024-12-31')&orig.sample_duration.isin(durs),'_line'])
 got=set(z.loc[z.selection_policy.eq(p),'source_row_number'])
 assert exp==got,(p,len(exp),len(got),len(exp-got),len(got-exp))

md='''# Pennsylvania PM2.5 data selection and 2023–2024 comparison

## Deliverables and recommended use

- `pa_pm25_analysis.csv` is a **policy-tagged, source-row-preserving extraction** of the Pennsylvania observations in `pm25_daily.csv`. It contains four separate selections. Do not append the policies together: the same source row intentionally appears in more than one policy where applicable. Filter to one `selection_policy` before analysis.
- Recommended primary stratum: **`24hr_block_average_only`** for a like-labelled year-to-year comparison, with the reported 30-day/9-month site-year eligibility rule and common-site cohort. Keep `1hr_daily_mean_only` and `24hour_duration_only` separate sensitivity strata. `strict_24h_like` is an additional scenario that pools the two labels that look like 24-hour averages; it is not the most conservative semantic choice because provider methods/protocols are absent.
- This is a monitoring-network summary, **not** a population-weighted Pennsylvania mean, a regulatory design-value calculation, or an estimate for unmonitored places.

## Input and harmonization record

Input: `pm25_daily.csv` (278,056 rows, 11 fields; 25,798,705 bytes), SHA-256 `5757397da99aced7c239f9cf7b6c3ec7b0d3a022095d24b66856e9254447acf1`. Analysis used `state_fips == 42`, dates from 2023-01-01 through 2024-12-31 inclusive. The input covers exactly 731 dates. Pennsylvania extraction: **91,805 rows**, **50 county/site identifier pairs**, **32 counties**. No rows were missing among the fields inspected; all values carry the single unit label `Micrograms/cubic meter (LC)`. Dates parsed as calendar dates (the source has no time-of-day or timezone). Coordinates span latitude 39.809330–42.141750 and longitude −80.484779 to −74.985166, plausible for the Pennsylvania sites; the source has no CRS or positional-accuracy metadata, so no reprojection or distance inference was performed.

Original observation fields, values, unit labels, date strings, POC, sample duration, observation count, coordinates and FIPS/site identifiers are retained in the CSV. `source_row_number` is the original CSV data-line number (header is line 1), for lineage; `year` is derived from `date_local`. No unit conversion, imputation, quality filtering, coordinate correction, interpolation or deduplication was applied. There is no provider record ID, QA-flag definition, method/instrument metadata, detection-limit information, or protocol in the supplied input. The output retains source values and labels rather than inferring these missing semantics.

## Why selection matters

The three source `sample_duration` labels are `24-HR BLK AVG` (43,149 PA rows), `1 HOUR` (43,739), and `24 HOUR` (4,917). The value field is already named `pm25_daily_mean`; records are daily dated values, not the original hourly time series. The label `1 HOUR` therefore does **not** establish that each supplied value is an hourly concentration; it is preserved as a distinct source stratum.

For **43,149** matching `(county, site, POC, date)` keys, there is one `1 HOUR` and one `24-HR BLK AVG` value. Their mean absolute difference is 0.0478 (in the source unit), the 95th percentile absolute difference is 0.0917, and the largest is 0.0958. This paired near-duplication means pooling both rows would double-weight many site/POC/dates. It does not prove they are duplicates or scientifically interchangeable. They are separate policy alternatives in the CSV; neither was deleted.

Geographic coverage also differs: the block-average and `1 HOUR` strata each cover the same 48 county/site pairs in 32 counties; the `24 HOUR` stratum covers 19 sites in 12 counties, a subset/narrower spatial footprint. Thus its result is not a statewide-equivalent comparison. No station locations were snapped, merged or treated as representative of counties.

## Reproducible comparison used for sensitivity assessment

For this assessment only, records were summarized in stages:

1. Select rows by policy and year. Within a site/date/duration, average across POCs; where a policy includes multiple durations (`strict_24h_like`), average the duration-specific site/day means with equal duration weight. This avoids weighting a site-day by the number of POCs or raw rows. It does not assert that POCs or duration methods are replicates.
2. Compute each county/site's annual mean from its available site-day means. Retain a site-year if it has at least **30 distinct observed days and observations in at least 9 calendar months**. This is a transparent screening rule, not an official completeness criterion. Because the data are daily records but monitoring schedules/protocols are unavailable, it should not be interpreted as proving unbiased annual coverage.
3. For the year-to-year contrast, use only sites meeting that rule in **both** years; each site is weighted equally. Report the mean of the site means for each year and the 2024 minus 2023 difference. This paired-site contrast limits changes caused solely by site membership. All input values remain available in the CSV to recalculate other estimands.

### Eligibility-screened paired-site results (µg/m³, as labelled in source)

| Selection policy | Eligible sites 2023 / 2024 | Common sites | 2023 paired-site mean | 2024 paired-site mean | 2024 − 2023 |
|---|---:|---:|---:|---:|---:|
| `24hr_block_average_only` (recommended primary) | 38 / 46 | 38 | 10.531 | 7.391 | −3.140 |
| `1hr_daily_mean_only` | 38 / 47 | 38 | 10.552 | 7.449 | −3.103 |
| `strict_24h_like` (block + 24 HOUR) | 40 / 48 | 40 | 10.221 | 7.312 | −2.909 |
| `24hour_duration_only` | 16 / 6 | 6 | 10.062 | 7.345 | −2.717 |

The duration-choice contrasts all indicate lower 2024 site means. For the preferred block-only stream, the paired-site estimate is −3.140 µg/m³. Across the four screened policies the result ranges from −2.717 to −3.140 µg/m³ (spread 0.423); the 24-hour-only result rests on just six common sites in 12 counties, so it is much less representative and should not be treated as equally informative. The two broad-coverage strata (`24-HR BLK AVG` and `1 HOUR`) give close contrasts (−3.140 and −3.103).

Selection weighting and screening also matter. Under block-only selection, the mean across all site-years without the 30-day/9-month screen, paired on sites present in both years, is −2.714 µg/m³ (48 paired sites) rather than −3.140 (38 eligible common sites). With no screen, corresponding paired differences are −2.692 for `1hr_daily_mean_only`, −2.544 for `strict_24h_like`, and −2.173 for `24hour_duration_only` (18 paired sites). These differences reflect changed eligibility/site composition, not a correction to the measurements. The screen did not reduce the block or hourly eligible count when strengthened to 60 days and 11 months; it did reduce the 24-hour-only 2023 eligible count (16 to 12), while its common cohort remained six. This shows the screen's effect is concentrated in sparse `24 HOUR` coverage.

As a separate descriptive view (not the paired equal-site estimator), the mean across all available site-days under block-only selection is 10.221 in 2023 and 7.155 in 2024; these give more influence to sites with more reported days. The CSV does not contain derived summaries; these numbers are reproducible by the staged rules above.

## Validation and limits

- Selection row counts in the CSV: `strict_24h_like` 48,066; `24hr_block_average_only` 43,149; `1hr_daily_mean_only` 43,739; `24hour_duration_only` 4,917. Each was reconciled to its exact eligible input row set. Source-row numbers are unique within each policy; duplicates across policies are intentional.
- No duplicate key was found within `(state, county, site, POC, date, sample_duration)`. PA values have 0 negative and 3 zero records. The maximum value is 258.945833; no automatic outlier deletion was applied because no source QA flags, methods or external validation evidence were supplied. All dates, units and numeric values in the extraction were retained.
- Source coordinates were checked for ranges and geographic plausibility, but CRS/datum and positional uncertainty are unknown. The results compare observed site networks only; they do not resolve spatial representativeness, unequal seasonal sampling, method equivalence, or missingness bias.
- The negative year contrasts are descriptive annual differences, not causal effects or proof of improved/worsened air quality at every site. Interpret them in light of changing site availability (notably the sparse `24 HOUR` stratum), potential protocol changes, and missing QA/protocol metadata. Do not infer standards attainment from these means.

Software used: Python `'''+platform.python_version()+'''`, pandas `'''+pd.__version__+'''`. Output was reopened and checked for the expected policy row counts, allowed duration labels, retained source lineage, date format, units and complete numeric values.
'''
(out/'sampling_policy.md').write_text(md,encoding='utf-8')
state={
 'objective':'Prepare Pennsylvania PM2.5 records for comparable 2023–2024 monitoring-network analysis and quantify sensitivity to data-selection choices.',
 'definitions':{'population':'Input rows with state_fips=42 and date_local 2023-01-01 through 2024-12-31 inclusive','observation':'Source daily PM2.5 mean record, identified by source row, county/site/POC/date/duration','primary_selection':'24-HR BLK AVG only; preserve 1 HOUR and 24 HOUR as separate sensitivity strata','analysis_estimand':'Equal-weight mean across site annual means for sites with >=30 observed days and >=9 observed months; paired common-site difference 2024 minus 2023','unit':'Retained as source label Micrograms/cubic meter (LC); no conversion'},
 'method':'Filter on state/date, preserve original rows with policy membership, compare four duration selections. Sensitivity summaries aggregate POC records within site-date-duration, then equal-weight duration means within site-day, annual site means, apply stated screen, and compute equal-site paired differences.',
 'inputs':[{'path':'input/pm25_daily.csv','rows':278056,'bytes':25798705,'sha256':'5757397da99aced7c239f9cf7b6c3ec7b0d3a022095d24b66856e9254447acf1,'date_field':'date_local','unit_field':'units','provenance':'user-supplied read-only input'}],
 'verified_evidence_artifacts':['pa_pm25_analysis.csv','sampling_policy.md'],
 'completed_operations':['Profiled schema, dates, nulls, units, durations, row counts, values, coordinates and site coverage.','Filtered PA FIPS 42 for 2023–2024 and built four policy-tagged source-row-preserving selections.','Compared paired hourly/block-average keys and duration-specific geographic coverage.','Computed site-day/site-year coverage summaries and paired-site sensitivity contrasts.','Reopened CSV and reconciled row counts, source lineages, dates, units and value completeness.'],
 'unresolved_assumptions':['No protocol or method metadata verifies equivalence between duration labels or POCs.','No QA flags, detection limits, positional accuracy or authoritative CRS provided.','30-day/9-month eligibility is an analytical screening rule, not a source/official criterion.','Monitoring sites are not a probability sample; network means do not estimate a population-wide spatial mean.'],
 'validation':{'output_policy_counts':counts,'unique_source_line_within_policy':True,'source_row_reconciliation':True,'csv_readback':True,'expected_unit_only':True,'all_values_nonnull':True,'csv_bytes':(out/'pa_pm25_analysis.csv').stat().st_size},
 'software':{'python':platform.python_version(),'pandas':pd.__version__},
 'next_action':'User/domain owner to supply protocol, method/QC and intended estimand criteria if stronger cross-duration or regulatory comparability is required.'
}
(out/'skill_task_state.json').write_text(json.dumps(state,indent=2),encoding='utf-8')
print('validated',counts,'csv bytes',(out/'pa_pm25_analysis.csv').stat().st_size,'md bytes',(out/'sampling_policy.md').stat().st_size)
print('state',out/'skill_task_state.json')