import os, hashlib
from pathlib import Path
import pandas as pd
out=Path(os.environ['AGENT_WORKSPACE'])
md='''# Pennsylvania PM2.5 2023–2024: selection policy and sensitivity

## Deliverables and interpretation

`pa_pm25_analysis.csv` contains site-year means plus state-year summary rows for six explicit selection policies. Concentrations are in **µg/m³**. The primary result is a descriptive comparison of the monitored Pennsylvania sites in the supplied file, not a population-, area-, or regulatory-design-weighted estimate. It does not establish that sites or measurement methods are interchangeable.

**Primary result:** using the primary policy below, the equally weighted mean of site-year means is **9.721 µg/m³ in 2023** and **7.101 µg/m³ in 2024**, a change of **−2.620 µg/m³** (2024 minus 2023). All 50 primary-policy sites contribute in each year and are the same matched cohort. The pooled site-day mean changes from **10.119** to **7.157 µg/m³** (−2.962), showing that weighting sites by the number of observed days changes the magnitude, especially in 2023.

Across the source-selection policies, the direction is consistent: every 2024 mean is below its 2023 counterpart. The equal-site year-to-year contrasts range from about **−2.18 to −2.94 µg/m³** (policy-specific annual means); matched-site changes range from **−2.17 to −2.82 µg/m³**. These are descriptive sensitivities, not uncertainty intervals or causal estimates.

## Input and processing

- Read-only input: `pm25_daily.csv` (SHA-256: `5757397da99aced7c239f9cf7b6c3ec7b0d3a022095d24b66856e9254447acf1`).
- State filter: `state_fips == 42` (Pennsylvania). Date filter: `date_local` from 2023-01-01 through 2024-12-31, inclusive. Input contains 51,112 Pennsylvania rows in 2023 and 40,693 in 2024 before duration/completeness selection.
- All retained records use `Micrograms/cubic meter (LC)`. Source `sample_duration` values are `1 HOUR`, `24 HOUR`, and `24-HR BLK AVG`. The `1 HOUR` records are daily summaries with `observation_count` contributing hourly observations, not individual hourly readings in this file.
- Station identity is the compound `(state_fips, county_fips, site_num)`. POC is treated as a source-level monitor/parameter occurrence, not as an independent site. Duplicate site/date records are therefore not treated as independent days.
- For each policy, records were reduced to one site-day by taking the arithmetic mean of all selected records at that site and local date (across available POCs and, where applicable, duration categories). The site-year value is the arithmetic mean of distinct site-day values. No imputation, temporal interpolation, unit conversion, spatial averaging, or outlier deletion was applied.
- No quality flags, method identifiers, detection limits, regulatory completeness schedules, or measurement uncertainty fields are present in the supplied table. No CRS is declared in the table; coordinates are carried through as supplied and were not used for distance/area calculations. `date_local` is a calendar date, not a timezone-resolved timestamp.

## Selection policies in the CSV

| CSV `policy` | Retained records / rule | Use and caveat |
|---|---|---|
| `primary_all_daily_hourly_ge18` | All `24 HOUR` and `24-HR BLK AVG`; `1 HOUR` daily summaries only where `observation_count >= 18` | Primary compromise: includes both daily-summary forms but avoids the most incomplete hourly-derived daily values. No minimum annual number of days was imposed. |
| `block_average_only` | `24-HR BLK AVG` only | Tests dependence on the block-average data stream. |
| `24_hour_duration_only` | Exact label `24 HOUR` only | Separate sensitivity for the differently labeled 24-hour stream; it has substantially fewer site-years and should not be treated as the preferred statewide estimate. |
| `hourly_derived_ge18` | `1 HOUR` only, with at least 18 contributing observations | Isolates the hourly-derived daily stream using the primary completeness cutoff. |
| `hourly_derived_any_count` | `1 HOUR` only, no hourly completeness cutoff | Deliberately permissive sensitivity; includes summaries with low hourly counts and is not preferred. |
| `primary_min150_site_days` | Primary record selection, then require at least 150 distinct site-days per site-year | Tests an annual coverage restriction. Because the set of qualifying sites differs by year, use the paired-site change for a cleaner fixed-cohort contrast. |

For each policy, the CSV has site-year rows and two `state_year_summary` rows (2023 and 2024). The state summary reports (1) `state_mean_equal_site_ug_m3`, the unweighted average of site-year means, and (2) `state_mean_pooled_site_day_ug_m3`, which weights each site-day equally and thus gives more weight to sites with more observations. It also reports the median site-year mean, count of sites, number of site-days, and the mean 2024-minus-2023 change among sites represented in both years (`paired_common_site_change_2024_minus_2023_ug_m3`, `paired_common_site_count`). For the 150-day policy, the paired statistic uses only sites meeting the cutoff in both years. Site-year rows report their annual mean, distinct day count, date span, and within-year standard deviation of daily values.

## Sensitivity results

Equal-site state means (µg/m³):

| Policy | 2023 | 2024 | Difference of annual means (2024−2023) | Paired common-site difference | Sites (2023 / 2024; paired) |
|---|---:|---:|---:|---:|---:|
| Primary all daily, hourly ≥18 | 9.721 | 7.101 | −2.620 | −2.620 | 50 / 50; 50 |
| Block average only | 9.839 | 7.125 | −2.714 | −2.714 | 48 / 48; 48 |
| `24 HOUR` only | 9.687 | 7.506 | −2.181 | −2.173 | 18 / 19; 18 |
| Hourly-derived, ≥18 | 9.883 | 7.173 | −2.710 | −2.711 | 48 / 48; 48 |
| Hourly-derived, any count | 9.874 | 7.182 | −2.692 | −2.692 | 48 / 48; 48 |
| Primary, ≥150 site-days/year | 10.109 | 7.169 | −2.940 | −2.819 | 43 / 47; 43 |

The 24-hour-only comparison is based on a small, changing set of sites; it is informative as a source-selection check, not as a robust statewide estimate. Adding the 150-day threshold alters the site composition (43 qualifying sites in 2023, 47 in 2024); its unmatched annual means imply a larger decrease than the same-site comparison. Equal-site versus pooled-site-day weighting also matters: for the primary selection, the pooled estimates are 10.119 and 7.157 µg/m³. The dominant conclusion—lower monitored daily means in 2024—persists under these alternatives, while the estimated size depends on site weighting, stream selection, and coverage rule.

## CSV structure and validation

`record_type` distinguishes `site_year` from `state_year_summary`; non-applicable fields are blank. The file contains 515 unique site-year-policy rows and 12 state-year summary rows, with no duplicate `(policy, year, county_fips, site_num)` site-year keys. Site-day values are not exported individually; the source and calculation rules above define their aggregation. Numeric precision in the CSV is written to six decimal places.

## Limitations

The input is a daily-summary extract without monitoring-method metadata or a sampling schedule. Duration labels and `observation_count` were used as supplied; the 18-hour cutoff is an explicit pragmatic sensitivity rule, not a claim of regulatory completeness. Selection of daily observations and station weighting can affect results. Equal station weighting is transparent but does not represent Pennsylvania residents, land area, or a regulatory design. Daily local dates were compared as labeled; no timezone harmonization is possible from date-only values. The analysis should not be interpreted as a compliance determination, exposure estimate, or proof that source streams are scientifically equivalent.
'''
(out/'sampling_policy.md').write_text(md)
# validate deliverables
r=pd.read_csv(out/'pa_pm25_analysis.csv')
assert r.shape[0]==527 and r.record_type.value_counts().to_dict()=={'site_year':515,'state_year_summary':12}
assert not r[r.record_type=='site_year'].duplicated(['policy','year','county_fips','site_num']).any()
assert len(r[(r.record_type=='state_year_summary')&(r.policy=='primary_all_daily_hourly_ge18')])==2
print('deliverables',[(p.name,p.stat().st_size) for p in [out/'pa_pm25_analysis.csv',out/'sampling_policy.md']])
print('md chars',len(md),'csv summary check passed')