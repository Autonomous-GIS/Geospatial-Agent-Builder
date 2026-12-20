# Pennsylvania PM2.5 monitor comparison audit (2023 vs 2024)

## Decision and result

The comparison is descriptive: it compares the annual average of the input's recorded `pm25_daily_mean` values for the same Pennsylvania site, POC, and exact `sample_duration` in each year. On the stated coverage screen, **37 of 50 sites support at least one comparison**, represented by **82 eligible monitor-duration rows**. The duration categories were kept separate: 1 HOUR: 37 monitor-duration comparisons; 24 HOUR: 8 monitor-duration comparisons; 24-HR BLK AVG: 37 monitor-duration comparisons. Multiple rows at a site (different POCs or durations) are intentionally not averaged together and are not independent site replicates.

The supported site identifiers (`state-county-site`, county in parentheses) are:

42-001-0001 (Adams); 42-003-0002 (Allegheny); 42-003-0008 (Allegheny); 42-003-0064 (Allegheny); 42-003-0067 (Allegheny); 42-003-1008 (Allegheny); 42-003-1301 (Allegheny); 42-003-1376 (Allegheny); 42-003-3007 (Allegheny); 42-005-0001 (Armstrong); 42-007-0008 (Beaver); 42-007-0014 (Beaver); 42-011-0011 (Berks); 42-013-0801 (Blair); 42-021-0011 (Cambria); 42-027-0100 (Centre); 42-029-0100 (Chester); 42-041-0101 (Cumberland); 42-043-0401 (Dauphin); 42-045-0002 (Delaware); 42-049-0003 (Erie); 42-063-0004 (Indiana); 42-071-0007 (Lancaster); 42-071-0012 (Lancaster); 42-077-0004 (Lehigh); 42-085-0100 (Mercer); 42-091-0013 (Montgomery); 42-095-0025 (Northampton); 42-101-0004 (Philadelphia); 42-101-0048 (Philadelphia); 42-101-0055 (Philadelphia); 42-101-0057 (Philadelphia); 42-101-0075 (Philadelphia); 42-101-0076 (Philadelphia); 42-125-0005 (Washington); 42-125-5001 (Washington); 42-133-0008 (York)

The 13 sites without a monitor-duration stratum passing the screen are: 42-015-0011 (Bradford); 42-043-1100 (Dauphin); 42-045-0109 (Delaware); 42-051-0524 (Fayette); 42-059-0002 (Greene); 42-069-2006 (Lackawanna); 42-075-0101 (Lebanon); 42-081-0419 (Lycoming); 42-115-0215 (Susquehanna); 42-117-4000 (Tioga); 42-125-5200 (Washington); 42-129-0008 (Westmoreland); 42-131-0010 (Wyoming). This does **not** mean those sites had no measurements in both years; it means the same monitor/duration did not meet the coverage rule. `site_coverage.csv` includes every monitor-duration stratum, including one-year-only and failed strata, with reasons.

Within the 82 screened rows, the 2024-minus-2023 annual mean difference ranges from **-6.10 to -2.24 Micrograms/cubic meter (LC)** (all are negative in these selected rows). This is only a description of the retained records, not a Pennsylvania-wide mean, official design value, compliance result, exposure estimate, or causal effect.

## Inputs and scope

- `pm25_daily.csv` (read-only local input): 278,056 rows across 5 state FIPS values; date range 2023-01-01 to 2024-12-31. Pennsylvania selection is `state_fips == 42`, yielding **91,805 rows**, **50 sites**, all on the 2023–2024 interval.
- Relevant fields inspected: `state_fips`, `county_fips`, `site_num`, `poc`, `latitude`, `longitude`, `date_local`, `pm25_daily_mean`, `units`, `observation_count`, `sample_duration`.
- Pennsylvania records have one recorded unit string: **Micrograms/cubic meter (LC)**. Sample durations are: `1 HOUR` (43,739 rows), `24 HOUR` (4,917 rows), `24-HR BLK AVG` (43,149 rows). Durations were not converted or pooled.
- `counties.geojson` was supplied with CRS84 coordinates. Used only to label counties from FIPS and check monitor point placement; no interpolation, area aggregation, or distance-based assignment was made.
- Provider/version, parameter code, measurement method, QA/qualifier definitions, monitor siting history, and explicit timestamp/time-zone convention were not included in the inputs. No external/network sources were used.

## Comparison rule and calculation

1. **Identity/comparability stratum:** `state_fips + county_fips + site_num + POC + sample_duration`. The same stratum must have observations in both years. The recorded unit was uniform in the Pennsylvania subset. POC and exact duration were retained; `1 HOUR`, `24 HOUR`, and `24-HR BLK AVG` results are separate. Similar labels do not establish that these duration categories are interchangeable.
2. **Coverage screen:** (a) each year has observations in all 12 calendar months; (b) the modal interval, in whole days between successive observed `date_local` values, is the same in 2023 and 2024; and (c) each year has at least 80% of the cadence-expected date count, where expected count is `ceil(calendar_days_in_year / modal_gap_days)`. This is a transparent descriptive screening rule, not an agency completeness rule. It adapts to the observed recurring cadence (for example, daily vs every-third-day sampling) but is only a proxy because the intended schedule was not supplied. It does not establish that the sample is seasonally or spatially representative.
3. **Estimand:** for each passing stratum, arithmetic mean, median, and quartiles of the supplied per-date `pm25_daily_mean` values in each calendar year; `mean_change_2024_minus_2023` is 2024 mean minus 2023 mean. Each date record receives equal weight; `observation_count` was not used as a weight. These are unmatched annual summaries, not paired-day changes. Shared month/day-of-year counts in the comparison CSV are a coverage diagnostic only (2024 includes Feb 29).
4. **No value/QA exclusions:** PM2.5 values were non-null in the PA subset. No qualifier/QA fields were present. Recorded zeros were retained rather than assumed missing; no unit conversion, imputation, outlier filtering, significance test, uncertainty interval, or regulatory calculation was applied.

## Coverage and validation

- The Pennsylvania subset contains **15 POC codes**, **3 exact duration strings**, and no nulls in the inspected fields. The unique observation key including site, POC, duration, and `date_local` had **0 duplicate records**.
- There are **220 distinct site–POC–duration strata** overall: **134** appear in both years, and **86** appear in only one year. Of the common 134, **82** pass; **52** fail the screen (46 have both incomplete month representation and <80% of cadence-expected observations; 6 fail the all-12-month condition only). No common stratum failed because modal cadence differed.
- All 50 site coordinate pairs were stable in the file and fell within both the supplied Pennsylvania geometry and the county indicated by FIPS. Coordinate range: latitude 39.80933–42.14175, longitude -80.48478–-74.98517. This is a plausibility/placement check, not a positional-accuracy guarantee or validation of monitor representativeness.
- Independently recomputing annual means for output records from raw PA rows agreed with CSV values within 0.000001 (CSV rounded to six decimal places). The comparison key is unique; output includes 82 supported rows. `site_coverage.csv` has 220 rows (one per distinct site–POC–duration stratum) spanning all 50 sites.
- Calendar-day coverage percentages are included as context. For monitors with recurring non-daily schedules, cadence coverage is the more relevant screening quantity; neither percentage is official regulatory completeness.

## Limitations and interpretation

The comparison is of recorded monitor data at fixed site/POC/duration, not of personal exposure or the Pennsylvania population. A site point and county assignment do not describe its atmospheric footprint. Annual means can still differ due to weather, emissions, temporal sampling, method changes, operations, or data validation; the source lacks metadata to assess these. The source has date but not sample start/end times, so no same-hour alignment is possible. Serial dependence is not modeled, and no inferential uncertainty is claimed. The supplied measurement semantics and data quality are insufficient for regulatory design values or compliance determinations.

## Output files

- `pa_monitor_comparison.csv` — the 82 strata passing the screen, with annual concentration summaries, mean/median changes, cadence/coverage, duration and POC preserved.
- `site_coverage.csv` — all 220 site–POC–duration strata with annual record/date/month coverage and screening status/reason; missing-year counts are zero and unavailable year-specific date/rate fields are blank.
- `audit.md` — this methods, decision, provenance, validation and limitations record.

Created in `AGENT_WORKSPACE`. Input files were not modified. Software: Python 3.11.17, pandas 2.3.3, NumPy 2.4.6.
