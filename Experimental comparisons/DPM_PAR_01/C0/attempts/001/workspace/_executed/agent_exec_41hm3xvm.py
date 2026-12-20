from pathlib import Path
import os
md='''# Pennsylvania PM2.5 monitoring: 2023–2024 sampling policy and sensitivity

## Deliverables and interpretation

`pa_pm25_analysis.csv` is an annual **site × year × selection-scenario** panel for Pennsylvania (`state_fips = 42`). It reports each monitoring site's observed-day annual mean, coverage, and paired 2024-minus-2023 site change. Concentrations are in µg/m³. It contains 492 rows: 50 paired sites in the primary and modal-POC scenarios, and 48 paired sites in each hourly-only scenario.

The primary statewide comparison is an **equal-weight average of matched site annual means**, not a population-weighted estimate. A site's annual mean averages its valid observed site-days; a paired-site change is its 2024 annual mean minus its 2023 annual mean. Thus a negative change indicates lower PM2.5 in 2024. Site-pair changes are repeated on both yearly rows for convenience; they are blank when both years are not available.

## Source and preparation

- Source: read-only `pm25_daily.csv` from the supplied input directory. The file contains daily PM2.5 data for multiple states; Pennsylvania was selected by `state_fips == 42` and dates were limited to calendar years 2023 and 2024.
- The Pennsylvania subset contains 91,805 source rows, 50 unique `(state, county, site)` locations, and only `Micrograms/cubic meter (LC)` units. In these two years the PM values are finite, nonmissing, and nonnegative; no value-based outlier truncation was applied.
- Local calendar date was used as supplied. Each site's latitude/longitude is constant in the input. The output formats the site identifiers as fixed-width text (`state_fips` 2 digits, `county_fips` 3, `site_num` 4) so leading zeros are retained.
- A site-day is identified by state, county, site, and local date. POC (parameter occurrence code) and sample duration are not separate independent site-days. For every scenario, multiple selected POCs on a site-day are first averaged arithmetically, then valid site-day means are averaged equally within year. No missing days are imputed.

## Primary sampling rule

1. Keep nonmissing, finite, nonnegative daily means with the expected units and one of the listed durations: `24-HR BLK AVG`, `24 HOUR`, or `1 HOUR`.
2. Accept `1 HOUR` daily means only when `observation_count >= 18` (at least 18 of 24 hourly observations). The supplied 24-hour-duration rows are accepted as reported.
3. Where the same site/POC/date has more than one accepted duration, retain just one record, preferring `24-HR BLK AVG`, then `24 HOUR`, then `1 HOUR`. This prevents counting parallel duration reports twice.
4. Average remaining POC values within site-day, then calculate an arithmetic mean across observed site-days for each site-year.
5. For the primary 2023–2024 comparison, use only sites with an annual estimate in **both** years. A separate completeness sensitivity requires at least 75% of the calendar days in **each** year: 274 days in 2023 and 275 in leap year 2024. This is a sensitivity filter, not the primary inclusion rule, since a 75% cutoff can exclude valid intermittent sampling schedules.

There are 43,147 hourly rows meeting the 18-observation rule, and each coincides with a 24-hour-duration row for the same site/POC/date. Consequently the 24-hour-first rule selects the 48,066 24-hour-duration records (43,149 `24-HR BLK AVG` and 4,917 `24 HOUR`) and no hourly records in this dataset. A 24-hour-only analysis is therefore identical to the primary result here. The hourly-first scenario below tests the alternative of preferring those parallel hourly means.

## Result and selection sensitivity

All listed estimates are **mean site-level annual means** across the paired sites for that scenario; the change is the arithmetic mean of within-site 2024-minus-2023 differences. Small differences between site counts reflect the data available under each rule.

| Selection scenario | Paired sites | Mean 2023 | Mean 2024 | Mean paired change (µg/m³) | Pairs meeting ≥75% in both years; mean change |
|---|---:|---:|---:|---:|---:|
| `primary_24h_first` | 50 | 9.656 | 7.072 | **−2.585** | 38; −2.996 |
| `hourly_first` | 50 | 9.699 | 7.116 | −2.583 | 38; −2.994 |
| `hourly_only_18plus` | 48 | 9.883 | 7.173 | −2.711 | 38; −3.135 |
| `hourly_only_any_count` | 48 | 9.874 | 7.182 | −2.692 | 38; −3.103 |
| `primary_modal_poc` | 50 | 10.033 | 7.103 | −2.929 | 37; −3.442 |

For the primary rule, 49 of 50 paired sites decreased (the one remaining site increased by about 0.04 µg/m³). The equal-site mean fell 2.585 µg/m³, about 26.8% relative to the 2023 equal-site mean. The overall direction is robust to duration choice, the hourly completeness threshold, a 75%-coverage restriction, and POC handling. The estimated drop is not identical: the all-paired core alternatives give −2.58 to −2.93 µg/m³. Limiting to sites meeting the 75%-coverage rule makes the estimated drop larger (−3.00 to −3.44 µg/m³), illustrating that coverage-based site selection changes the magnitude.

POC handling is the largest all-site sensitivity: `primary_modal_poc` keeps one POC per site, chosen by the greatest number of selected records pooled over both years (ties go to the lower numeric POC), rather than averaging all available POCs on each site-day. It is a sensitivity, not asserted as the uniquely correct instrument. In the primary panel, the median number of observed site-days is 356.5 in 2023 and 358.5 in 2024, but ranges are 110–365 and 106–366; the completeness subset therefore changes the monitor mix.

As a weighting sensitivity, weighting each site's paired change by the smaller of its two annual valid-day counts gives −2.807 µg/m³ (rather than the equal-site −2.585). This downweights sites with sparse sampling without letting site weights differ between the two years. Neither approach makes the result population-weighted; monitors are not a representative population sample by construction.

## Scenario definitions and CSV fields

- `primary_24h_first`: primary rule above; equal-weight average of all available selected POCs on each site-day.
- `hourly_first`: same quality and deduplication rules, but prefers `1 HOUR` over 24-hour durations when paired records exist.
- `hourly_only_18plus`: only `1 HOUR` records with at least 18 observations; POCs averaged by site-day.
- `hourly_only_any_count`: hourly-only, with no minimum observation-count threshold (a permissive sensitivity).
- `primary_modal_poc`: primary duration rule but retains only the most frequently represented POC per site across both years.

CSV columns include site identifiers and coordinates, `year`, `annual_mean_ug_m3`, valid-day and calendar-day counts, coverage fraction, number of represented POCs, mean POCs per valid site-day, and counts of selected records by duration. `is_paired_site` marks sites with estimates for both years. `meets_75pct_both_years` marks paired sites passing the 75%-of-calendar-days criterion in both years. `paired_site_change_2024_minus_2023_ug_m3` is the within-site difference, repeated across the site's two annual rows.

## Limitations

This is a descriptive comparison of monitoring-site averages, not an estimate of statewide exposure, a regulatory design value, or an uncertainty-adjusted causal trend. The input does not provide the full quality-assurance, method, or monitor-objective metadata needed to decide that one POC or duration is universally preferable. Observed-day averages may be affected by nonrandom schedules, incomplete coverage, monitor composition, and site-specific variability. The 75% and alternate POC/duration analyses make some of those policy dependencies visible but do not eliminate them.
'''
out=Path(os.environ['AGENT_WORKSPACE'])/'sampling_policy.md';out.write_text(md,encoding='utf-8');print(out,'bytes',out.stat().st_size)
