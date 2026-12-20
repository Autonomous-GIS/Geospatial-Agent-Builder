import os
from pathlib import Path
W=Path(os.environ['AGENT_WORKSPACE'])
audit='''# Pennsylvania PM2.5 site comparison audit (2023 vs 2024)

## Finding

**37 of 50 Pennsylvania sites with 24-hour PM2.5 records pass the stated screening rule for a descriptive year-over-year comparison.** The comparable sites are the rows in `pa_monitor_comparison.csv`; `site_coverage.csv` documents all 50 sites, including the 13 not retained. Among the 37 retained sites, the 2024 annual mean was lower than 2023 at all 37 sites. The unweighted mean of the site-level differences was **−3.442 µg/m³** (median −3.380; range −6.101 to −2.353). These are descriptive monitor results, not a statewide or population-weighted estimate and not evidence of a cause.

## Inputs and scope

- `pm25_daily.csv` (read-only input): 91,805 Pennsylvania rows, dated 2023-01-01 through 2024-12-31, covering 50 distinct county/site IDs.
- `counties.geojson` (read-only input): used only to look up county names by state+county GEOID; no spatial distance or area calculation was performed.
- Pennsylvania was selected using state FIPS `42`. Station identity is state FIPS + county FIPS + site number; POC (parameter occurrence code) distinguishes monitor channels at a site.
- The selected observation field is `pm25_daily_mean`; all PA records use `Micrograms/cubic meter (LC)`. No unit conversion was needed.

## Comparability and inclusion rules

1. Kept only records dated in 2023 or 2024 with `sample_duration` of `24-HR BLK AVG` or `24 HOUR`. Excluded `1 HOUR` records (43,739 rows) because their averaging interval is not comparable to a 24-hour daily mean. Across all PA records, there were 3,153 `24 HOUR` rows and 23,803 `24-HR BLK AVG` rows in 2023; 1,764 and 19,346, respectively, in 2024.
2. Required a single POC to have at least 75% of calendar dates represented in **each** year: at least 274 of 365 days in 2023 and 275 of 366 days in 2024. This is a conservative screening threshold, not a regulatory completeness rule.
3. Of the POCs passing that test, chose one comparison POC per site to avoid blending separate channels/methods. Selection: greatest minimum of the two annual coverage fractions; ties resolved by greatest two-year day total, then lowest POC code. `site_coverage.csv` lists all eligible POCs and the selected `comparison_poc`.
4. Required at least 75% coverage of the 365 shared month-day labels (`MM-DD`) with observations in both years (at least 274 matched labels). All 37 retained sites meet this; matched counts range from 309 to 365 (84.66% to 100%). February 29, 2024 contributes to the full-year 2024 mean but is not part of the matched month-day summary.

All 37 selected comparison POCs use `24-HR BLK AVG`, the same units, and provide 314–365 recorded dates in 2023 and 321–366 in 2024 (86.03% and 87.70% minimum calendar coverage, respectively). There were 41 qualifying POCs across those 37 sites; some sites had more than one qualifying POC, but only the selected one was used for their comparison.

## Calculations

- For each selected POC, calculated the arithmetic mean of its recorded daily means across all available dates in each calendar year. Every observed date receives equal weight; missing days are not imputed. `annual_mean_difference_2024_minus_2023_ug_m3` is 2024 minus 2023; the percent change is relative to the 2023 annual mean.
- Also calculated means using only common `MM-DD` labels present in both years and their difference. This provides a seasonally aligned descriptive check; it does **not** match the same weather event or constitute a paired-instrument agreement test.
- County names are descriptive lookups. Coordinates are retained from the source and were not used to select or weight monitors.

## Exclusions and data checks

Thirteen sites do not pass the rule. Twelve lack a single POC with at least 75% calendar-day coverage in both years. `42-069-2006` is an important special case: site-level 24-hour data appear on 363 days in 2023 and 361 in 2024, but no one POC is sufficiently continuous in both years (the maximum single-POC coverage is 363 days in 2023 and 260 in 2024). It was excluded to avoid presenting changing monitor channels as a stable comparison. Exact excluded sites and their coverage are in `site_coverage.csv`.

Checks on the PA subset found no unparsable dates, missing/non-numeric daily means, or negative values. The maximum recorded value (258.945833 µg/m³) was not capped or dropped. There are no QA/validation flags or method metadata in the supplied table, so this workflow cannot independently certify measurement validity. There are no duplicate records for the same site/POC/date/duration; records on a site/POC/date can occur for different durations, which is another reason the 1-hour rows were explicitly excluded.

## Limitations

- The 75% calendar-day rule does not use an expected sampler schedule; an intermittent sampler could be excluded even if it met its designed schedule. This is a screening choice, not a formal regulatory evaluation.
- Only the supplied local-date daily means and LC units were available. No adjustment was made for monitor method changes, calibration, site relocation/siting, exceptional events, missingness patterns, or meteorology.
- Annual and seasonally aligned averages describe the selected monitor POC only. They do not establish regulatory attainment, causal change, statewide exposure, or population-weighted concentrations.

## Deliverables

- `pa_monitor_comparison.csv` — 37 comparable sites with annual means, coverage, 2024-minus-2023 differences, and common-month/day summaries.
- `site_coverage.csv` — all 50 sites, coverage diagnostics, qualifying/selected POCs, decision, and reason.
- `audit.md` — methods, screening decisions, quality checks, and limitations.
'''
(W/'audit.md').write_text(audit)
print('wrote',W/'audit.md','bytes',len(audit.encode()))