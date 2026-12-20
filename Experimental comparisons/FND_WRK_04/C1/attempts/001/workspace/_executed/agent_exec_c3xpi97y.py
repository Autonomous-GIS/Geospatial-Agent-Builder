from pathlib import Path
import os
out=Path(os.environ['AGENT_WORKSPACE'])
text='''# PM2.5 regional change comparison: Pennsylvania vs Washington

## Conclusion

**Recorded annual PM2.5 fell more in Pennsylvania than in Washington from 2023 to 2024** under the monitoring-site comparisons tested. In the primary matched-monitor analysis, Pennsylvania decreased by **2.996 µg/m³ (28.9%)**, versus **1.390 µg/m³ (19.0%)** in Washington. Thus the PA-minus-WA signed change is **−1.606 µg/m³** (equivalently, the magnitude of the PA decline is 1.606 µg/m³ greater), and the percent-change difference is **−9.95 percentage points**.

This is a comparison of annual means at the supplied monitoring sites, not an estimate of every location or resident's exposure. It is descriptive and does not identify why concentrations changed.

## Input files and scope

- `pm25_daily.csv`: daily PM2.5 mean records and station metadata. The supplied unit string is `Micrograms/cubic meter (LC)` throughout. Dates cover 2023-01-01 through 2024-12-31 for these two states.
- `county_population.csv`: used only for the explicitly labeled county-population-weighted sensitivity analysis.
- `counties.geojson`: not needed for a state-level comparison; no county geometry, interpolation, or map was constructed.
- State FIPS: Pennsylvania 42; Washington 53. The station key used was `(state_fips, county_fips, site_num)`; POC was handled as a measurement channel within each station.

The source contains 91,805 rows for PA and 31,052 for WA across these two years. It includes `1 HOUR`, `24-HR BLK AVG`, and `24 HOUR` sample-duration classes. A one-hour-derived daily summary can coexist with a 24-hour/block daily summary for the same station-day; treating both as separate daily observations would double-count overlapping information.

## Primary method

1. Parse `date_local` and retain 2023 and 2024 records for FIPS 42 and 53. The source has one unit string; no unit conversion was applied.
2. Use 24-hour duration rows (`24-HR BLK AVG` and `24 HOUR`) for the primary comparison. If the same station/POC/date has both, retain `24-HR BLK AVG` in preference to `24 HOUR`. Exclude `1 HOUR` from the main series to avoid blending overlapping duration summaries.
3. Collapse remaining records to a daily station mean across POCs for each `(state, county, site, date)`. Do not count POCs as independent monitoring locations.
4. For each station and year, calculate the arithmetic mean of available daily values and observed-day coverage (`unique observed days / 365` in 2023 or `/ 366` in 2024). Do not interpolate missing dates.
5. Require at least 75% calendar-day coverage in **each** year, then retain the same stations in both years. This gives 38 paired PA monitor sites and 19 paired WA sites. Compute each state-year mean as the unweighted mean of station annual means, so a high-frequency site does not dominate the state summary.
6. Compute change as `2024 mean − 2023 mean`; percent change is `(2024 mean / 2023 mean − 1) × 100`.

This is an equal-monitor summary of the observed network. It is not area-weighted or population-weighted, and should not be interpreted as a statewide spatial mean.

## Primary results

| State | 2023 mean (µg/m³) | 2024 mean (µg/m³) | Change (µg/m³) | Percent change | Paired sites |
|---|---:|---:|---:|---:|---:|
| Pennsylvania | 10.358 | 7.362 | −2.996 | −28.9% | 38 |
| Washington | 7.327 | 5.937 | −1.390 | −19.0% | 19 |

The first (2023) annual mean is higher in Pennsylvania in this selected monitor panel; the comparison above concerns the *change*, not which state had the higher absolute concentration in either year.

## Robustness and uncertainty

The direction is stable across the sensitivity analyses in `regional_change.csv`: all eight specifications show a larger decrease in Pennsylvania. Across them, the PA-minus-WA difference in signed changes ranges from **−1.859 to −1.129 µg/m³**. Alternatives include a year-specific eligible network, paired sites without a coverage threshold, pooling daily observations, using 1-hour-derived daily summaries separately, county means weighted by 2024 county population, equal weighting of qualifying monthly means, and excluding negative source values.

A site-level bootstrap resampled paired station annual changes independently within each state (50,000 resamples; NumPy random seed 20250308). The percentile 95% interval for the PA-minus-WA change was **−2.110 to −1.086 µg/m³**; all bootstrap resamples retained the direction. This describes how the contrast varies across the observed monitor sites under resampling. It is **not** a complete inferential interval for statewide pollution: it does not account for weather or year-to-year variability, temporal dependence, measurement-system uncertainty, spatial dependence, or how representative the monitor network is.

The month-balanced sensitivity required at least 75% of days observed in a month and at least 10 qualifying months per year; it used 37 paired PA sites and 19 WA sites. The county-population-weighted sensitivity covers only common counties with eligible monitoring data (24 PA counties, 12 WA counties). Applying county population weights to monitor-based county averages does **not** make those values population exposure estimates, since a monitor need not represent its county.

## Data quality and interpretation limitations

- The source table has no explicit quality-flag, instrument-history, or station-move fields. No source-specific flag filtering or station-history correction was possible.
- There are negative recorded values in Washington (221 source rows across duration classes; none in Pennsylvania). Because no QA metadata or provider rule was supplied, the primary analysis does not silently clip them. Excluding negative source measurements is a sensitivity check and does not reverse the comparison. Negative instrument-level values should not be construed as physically negative ambient concentrations.
- Daily coverage is a completeness check, not a guarantee of representative sampling. Coverage thresholds and weighting choices can affect the level and change.
- No weather normalization was performed. Differences may reflect emissions, meteorology, episodic events, network/measurement changes, or combinations of factors; this analysis cannot attribute cause.
- These arithmetic annual means are not a regulatory design value or a compliance assessment. They do not substitute for a standard's specified metric, averaging convention, completeness rules, and multi-year period.

## Output files

- `regional_change.csv`: state-year means, changes, percentage changes, units, count of paired monitors, comparison method, and sensitivity specifications. `analysis_unit` and `n_counties_paired` distinguish the county-weighted sensitivity from monitor-site analyses.
- `comparison_support.csv`: key comparison contrasts, bootstrap interval, support/coverage diagnostics, data definitions, and interpretation notes.
- `workflow.md`: this methods and limitations record.

## Reproducibility and validation

Analysis used Python with pandas 2.3.3 and NumPy 2.4.6. The source inputs were read without modification; output files were written to the workspace. Validation checks included confirming the input unit string and durations, checking date range and state/year counts, enforcing the 75% paired coverage rule, reviewing alternate duration and weighting methods, verifying all sensitivity contrasts have the same direction, and reopening the generated CSV files for schema/row-count checks.
'''
(out/'workflow.md').write_text(text)
print((out/'workflow.md').stat().st_size)