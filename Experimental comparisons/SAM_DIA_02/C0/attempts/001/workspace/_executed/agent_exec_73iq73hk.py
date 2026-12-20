from pathlib import Path
import pandas as pd, os
w=Path(os.environ['AGENT_WORKSPACE'])
c=pd.read_csv(w/'pa_monitor_comparison.csv');s=pd.read_csv(w/'site_coverage.csv')
lines=f'''# Pennsylvania PM2.5 monitor comparison audit

## Result

- **{len(c)} monitor-stream comparisons** meet the stated screening rule, representing **{c.site_id.nunique()} distinct Pennsylvania site IDs**.
- Eligible comparisons: **{(c.sample_duration == '24-HR BLK AVG').sum()}** `24-HR BLK AVG` streams and **{(c.sample_duration == '24 HOUR').sum()}** `24 HOUR` streams. Streams remain separate by site, POC, and sample duration; separate POCs at a site are not blended.
- All {len(c)} eligible stream-level differences (`2024 mean − 2023 mean`) are negative in this dataset; this is a descriptive result for these records, not an attribution or causal conclusion.

## Method

1. Read `pm25_daily.csv` from the provided read-only input and retained rows with `state_fips = 42` and local dates in calendar years 2023 and 2024. The source reports PM2.5 in `Micrograms/cubic meter (LC)` for the Pennsylvania records.
2. Defined a monitor stream by state FIPS, county FIPS, site number, POC, and `sample_duration`. Each available stream/year was summarized as the arithmetic mean of its recorded `pm25_daily_mean` values and the number of distinct dates with a recorded value. Source data had no duplicate dates within a stream and duration, and no missing concentration values among the selected Pennsylvania rows.
3. A stream is eligible only when the **same sample duration** is available in both years, is a 24-hour duration (`24-HR BLK AVG` or `24 HOUR`), and has at least **75% of calendar days** represented in each year: at least {__import__('math').ceil(.75*365)} of 365 days in 2023 and {__import__('math').ceil(.75*366)} of 366 days in 2024. The annual mean uses all available days for that stream/year; it is not restricted to matched dates.
4. `1 HOUR` rows are shown in coverage, but are excluded from comparison because they are subdaily measurements and are not interchangeable with 24-hour daily concentrations. The two 24-hour duration labels are also not combined. POC is retained to avoid blending distinct monitors at one site.
5. `change_2024_minus_2023` is the 2024 annual arithmetic mean minus the 2023 annual mean. `percent_change` is that difference divided by the 2023 mean, times 100. These are descriptive year-specific averages; differences in sampled dates, monitoring schedule, or method can affect comparisons. Coverage percentage is days with records divided by calendar days, not an EPA regulatory completeness determination or an inferred sampling-schedule completion rate.

## Deliverables

- `pa_monitor_comparison.csv`: one row per eligible site/POC/sample-duration stream, with annual means, observed-day counts, differences, coverage, and site coordinates.
- `site_coverage.csv`: all {len(s)} observed site/POC/sample-duration streams in the two-year data, including days and calendar-day coverage by year, eligibility, and an exclusion/inclusion reason. It includes {s.site_id.nunique()} unique site IDs.

## Validation

The comparison file has {len(c)} rows and {c[['site_id','poc','sample_duration']].drop_duplicates().shape[0]} distinct stream keys. Its eligible-row count agrees with the eligible count in `site_coverage.csv`. Both CSVs retain the original unit label; site IDs are formatted as state-county-site FIPS components (`SS-CCC-NNNN`), and monitor IDs append the POC.
'''
(w/'audit.md').write_text(lines)
print('audit created', (w/'audit.md').stat().st_size)
