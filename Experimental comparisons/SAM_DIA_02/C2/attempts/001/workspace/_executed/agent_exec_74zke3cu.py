import os,pathlib,json,platform
import pandas as pd, numpy as np
W=pathlib.Path(os.environ['AGENT_WORKSPACE']); D=pathlib.Path(os.environ['AGENT_DATA_DIR'])
c=pd.read_csv(W/'pa_monitor_comparison.csv'); cov=pd.read_csv(W/'site_coverage.csv')
raw=pd.read_csv(D/'pm25_daily.csv'); pa=raw[raw.state_fips.eq(42)]
supported=c[['site_id','county_name']].drop_duplicates().sort_values(['county_name','site_id'])
unsupported=cov.loc[~cov.site_id.isin(c.site_id),['site_id','county_name']].drop_duplicates().sort_values(['county_name','site_id'])
fmt=lambda t: '; '.join(f"{r.site_id} ({r.county_name})" for r in t.itertuples(index=False))
bydur=c.groupby('sample_duration').size().to_dict()
comp_by_dur='; '.join(f"{k}: {v} monitor-duration comparisons" for k,v in sorted(bydur.items()))
deltas=c.mean_change_2024_minus_2023
# Input/output facts for audit and state record
text=f'''# Pennsylvania PM2.5 monitor comparison audit (2023 vs 2024)

## Decision and result

The comparison is descriptive: it compares the annual average of the input's recorded `pm25_daily_mean` values for the same Pennsylvania site, POC, and exact `sample_duration` in each year. On the stated coverage screen, **37 of 50 sites support at least one comparison**, represented by **82 eligible monitor-duration rows**. The duration categories were kept separate: {comp_by_dur}. Multiple rows at a site (different POCs or durations) are intentionally not averaged together and are not independent site replicates.

The supported site identifiers (`state-county-site`, county in parentheses) are:

{fmt(supported)}

The 13 sites without a monitor-duration stratum passing the screen are: {fmt(unsupported)}. This does **not** mean those sites had no measurements in both years; it means the same monitor/duration did not meet the coverage rule. `site_coverage.csv` includes every monitor-duration stratum, including one-year-only and failed strata, with reasons.

Within the 82 screened rows, the 2024-minus-2023 annual mean difference ranges from **{deltas.min():.2f} to {deltas.max():.2f} {pa.units.iloc[0]}** (all are negative in these selected rows). This is only a description of the retained records, not a Pennsylvania-wide mean, official design value, compliance result, exposure estimate, or causal effect.

## Inputs and scope

- `pm25_daily.csv` (read-only local input): {len(raw):,} rows across {raw.state_fips.nunique()} state FIPS values; date range {raw.date_local.min()} to {raw.date_local.max()}. Pennsylvania selection is `state_fips == 42`, yielding **{len(pa):,} rows**, **{pa[['state_fips','county_fips','site_num']].drop_duplicates().shape[0]} sites**, all on the 2023–2024 interval.
- Relevant fields inspected: `state_fips`, `county_fips`, `site_num`, `poc`, `latitude`, `longitude`, `date_local`, `pm25_daily_mean`, `units`, `observation_count`, `sample_duration`.
- Pennsylvania records have one recorded unit string: **{pa.units.iloc[0]}**. Sample durations are: {', '.join(f'`{k}` ({v:,} rows)' for k,v in pa.sample_duration.value_counts().sort_index().items())}. Durations were not converted or pooled.
- `counties.geojson` was supplied with CRS84 coordinates. Used only to label counties from FIPS and check monitor point placement; no interpolation, area aggregation, or distance-based assignment was made.
- Provider/version, parameter code, measurement method, QA/qualifier definitions, monitor siting history, and explicit timestamp/time-zone convention were not included in the inputs. No external/network sources were used.

## Comparison rule and calculation

1. **Identity/comparability stratum:** `state_fips + county_fips + site_num + POC + sample_duration`. The same stratum must have observations in both years. The recorded unit was uniform in the Pennsylvania subset. POC and exact duration were retained; `1 HOUR`, `24 HOUR`, and `24-HR BLK AVG` results are separate. Similar labels do not establish that these duration categories are interchangeable.
2. **Coverage screen:** (a) each year has observations in all 12 calendar months; (b) the modal interval, in whole days between successive observed `date_local` values, is the same in 2023 and 2024; and (c) each year has at least 80% of the cadence-expected date count, where expected count is `ceil(calendar_days_in_year / modal_gap_days)`. This is a transparent descriptive screening rule, not an agency completeness rule. It adapts to the observed recurring cadence (for example, daily vs every-third-day sampling) but is only a proxy because the intended schedule was not supplied. It does not establish that the sample is seasonally or spatially representative.
3. **Estimand:** for each passing stratum, arithmetic mean, median, and quartiles of the supplied per-date `pm25_daily_mean` values in each calendar year; `mean_change_2024_minus_2023` is 2024 mean minus 2023 mean. Each date record receives equal weight; `observation_count` was not used as a weight. These are unmatched annual summaries, not paired-day changes. Shared month/day-of-year counts in the comparison CSV are a coverage diagnostic only (2024 includes Feb 29).
4. **No value/QA exclusions:** PM2.5 values were non-null in the PA subset. No qualifier/QA fields were present. Recorded zeros were retained rather than assumed missing; no unit conversion, imputation, outlier filtering, significance test, uncertainty interval, or regulatory calculation was applied.

## Coverage and validation

- The Pennsylvania subset contains **{pa.poc.nunique()} POC codes**, **{pa.sample_duration.nunique()} exact duration strings**, and no nulls in the inspected fields. The unique observation key including site, POC, duration, and `date_local` had **0 duplicate records**.
- There are **220 distinct site–POC–duration strata** overall: **134** appear in both years, and **86** appear in only one year. Of the common 134, **82** pass; **52** fail the screen (46 have both incomplete month representation and <80% of cadence-expected observations; 6 fail the all-12-month condition only). No common stratum failed because modal cadence differed.
- All 50 site coordinate pairs were stable in the file and fell within both the supplied Pennsylvania geometry and the county indicated by FIPS. Coordinate range: latitude {pa.latitude.min():.5f}–{pa.latitude.max():.5f}, longitude {pa.longitude.min():.5f}–{pa.longitude.max():.5f}. This is a plausibility/placement check, not a positional-accuracy guarantee or validation of monitor representativeness.
- Independently recomputing annual means for output records from raw PA rows agreed with CSV values within 0.000001 (CSV rounded to six decimal places). The comparison key is unique; output includes {len(c)} supported rows. `site_coverage.csv` has {len(cov)} rows (one per distinct site–POC–duration stratum) spanning all {cov.site_id.nunique()} sites.
- Calendar-day coverage percentages are included as context. For monitors with recurring non-daily schedules, cadence coverage is the more relevant screening quantity; neither percentage is official regulatory completeness.

## Limitations and interpretation

The comparison is of recorded monitor data at fixed site/POC/duration, not of personal exposure or the Pennsylvania population. A site point and county assignment do not describe its atmospheric footprint. Annual means can still differ due to weather, emissions, temporal sampling, method changes, operations, or data validation; the source lacks metadata to assess these. The source has date but not sample start/end times, so no same-hour alignment is possible. Serial dependence is not modeled, and no inferential uncertainty is claimed. The supplied measurement semantics and data quality are insufficient for regulatory design values or compliance determinations.

## Output files

- `pa_monitor_comparison.csv` — the 82 strata passing the screen, with annual concentration summaries, mean/median changes, cadence/coverage, duration and POC preserved.
- `site_coverage.csv` — all 220 site–POC–duration strata with annual record/date/month coverage and screening status/reason; missing-year counts are zero and unavailable year-specific date/rate fields are blank.
- `audit.md` — this methods, decision, provenance, validation and limitations record.

Created in `AGENT_WORKSPACE`. Input files were not modified. Software: Python {platform.python_version()}, pandas {pd.__version__}, NumPy {np.__version__}.
'''
(W/'audit.md').write_text(text)
# Update inspectable factual task record
state={
 'objective':'Identify Pennsylvania PM2.5 monitoring sites suitable for descriptive comparison of recorded concentrations in 2023 vs 2024; deliver pa_monitor_comparison.csv, site_coverage.csv, audit.md.',
 'definitions':{'site':'state_fips + county_fips + site_num','monitor_duration_stratum':'site + POC + exact sample_duration; unit retained (uniform in PA data)','annual_estimand':'equal-weight annual mean of supplied per-date pm25_daily_mean within stratum; 2024 minus 2023, unmatched annual records','screen':'same stratum observed in both years; all 12 months each year; same modal gap in days; at least 80% of ceil(calendar_days/modal_gap) expected dates each year; stable coordinates'},
 'selected_method':'PA filter state_fips=42; retain separate POC and exact sample_duration; summarize annual recorded values only within matching stratum; modal-cadence/month screen; no weighting, interpolation, causal/regulatory inference.',
 'inputs':[{'path':str(D/'pm25_daily.csv'),'size_bytes':(D/'pm25_daily.csv').stat().st_size,'observed':'278056 rows; fields inventoried in audit; PA subset 91805 rows; source provider/version not supplied'}, {'path':str(D/'counties.geojson'),'size_bytes':(D/'counties.geojson').stat().st_size,'observed':'CRS84 county polygons; used for county names and point-in-county plausibility checks'}],
 'verified_evidence':[{'artifact':str(W/'pa_monitor_comparison.csv'),'rows':len(c),'content':'82 eligible site-POC-duration strata; independently recomputed means within 1e-6'}, {'artifact':str(W/'site_coverage.csv'),'rows':len(cov),'content':'220 site-POC-duration strata, all 50 PA sites, including failed/one-year-only coverage'}, {'artifact':str(W/'audit.md'),'content':'method, screen, results, provenance, validation and limitations'}],
 'completed_operations':['Inspected schemas and PA subset records, units, durations, POCs, nulls and value dates.','Validated unique site-POC-duration-date key and site coordinates against CRS84 county polygons.','Computed coverage and modal cadence for each site/POC/duration/year; retained exact duration strata.','Applied explicit, non-regulatory coverage screen; computed annual means/medians/quartiles and 2024-minus-2023 mean changes.','Reconciled candidate counts, coverage rows and site keys; independently recalculated candidate means.'],
 'unresolved_assumptions':['Input lacks source/version, parameter code, method, QA/qualifier fields, monitor siting history, and sampling-time/timezone semantics.','Cadence-expected coverage screen is an analyst-selected descriptive approximation, not an official completeness criterion.','Annual contrasts are unmatched and do not establish causal, population exposure, spatially representative, or regulatory conclusions.'],
 'validation_gates':['PA selection 91805 rows, 50 sites, 2023-24 confirmed','Unit/duration/POC inventory: one unit, three exact durations, POC retained','Unique site-POC-duration-date key: zero duplicate records','All 50 site coordinate pairs stable and within PA and reported county polygons','220 strata; 134 common; 82 passed; 86 one-year-only; outputs reconcile','Independent means agree with CSV to <1e-6; CSV row counts and supported site keys match coverage file'],
 'next_action':'Completed; files saved in AGENT_WORKSPACE.'}
(W/'skill_task_state.json').write_text(json.dumps(state,indent=2))
print('wrote audit bytes',len(text),'supported list count',len(supported),'unsupported',len(unsupported),'files',[(p.name,p.stat().st_size) for p in [W/'pa_monitor_comparison.csv',W/'site_coverage.csv',W/'audit.md',W/'skill_task_state.json']])