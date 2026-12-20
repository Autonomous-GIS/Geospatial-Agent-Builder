from pathlib import Path
import os
out=Path(os.environ['AGENT_WORKSPACE'])
text='''# Pennsylvania PM₂.₅ comparison: 2023 vs 2024

## Bottom line

The supplied records support a **clear descriptive decrease in recorded daily PM₂.₅ values in 2024 relative to 2023**. The direction is reasonably robust to a consistent duration, a common set of sites, and a stricter matched-channel check. The precise size of the statewide change is less reliable: 2023 includes a very large June episode, monitoring-channel composition changed, and these files contain no QA/validation metadata or design weights. This is not a compliance finding, a population-exposure estimate, or evidence that a particular cause produced the difference.

## What was analyzed

Input: `pm25_daily.csv` from the provided read-only inputs. It contains 278,056 rows across jurisdictions; 91,805 rows have Pennsylvania state FIPS 42 and dates in 2023–2024 (51,112 in 2023; 40,693 in 2024). All PA records use the source unit label `Micrograms/cubic meter (LC)`. No external source or standard was applied.

The input is a daily-value table with multiple records at the same station/date, not one independent statewide observation per row. PA rows span three `sample_duration` labels:

| Duration label | 2023 rows | 2024 rows |
|---|---:|---:|
| `1 HOUR` | 24,156 | 19,583 |
| `24 HOUR` | 3,153 | 1,764 |
| `24-HR BLK AVG` | 23,803 | 19,346 |

For the main comparison, I used `24-HR BLK AVG` only. Within each station (state/county/site) and local date, I averaged available POC records to form one station-day value; annual station means then average the available station-days. This avoids giving a site-date extra weight simply because it has multiple POCs. There are 50 PA station identifiers in the input; 48 have this duration in both years, and two have no `24-HR BLK AVG` records. Coordinates are stable within station identifiers.

## Results

- In the panel of **38 stations with at least 300 observed station-days in each year** (an analytical coverage screen, not a regulatory completeness rule), the equal-weighted average of station annual means was **10.53 µg/m³ in 2023** and **7.39 µg/m³ in 2024**: **−3.14 µg/m³ (−29.8%)**. Mean coverage in this panel was about 353 days in 2023 and 356 in 2024.
- An independent like-for-like check using individual site–POC channels with at least 300 days in both years (40 channels) found **10.86 versus 7.39 µg/m³**, a **31.9% decrease**. This supports the direction despite channel turnover; channels are not necessarily independent monitors.
- A station-day pooled estimate across all 48 stations with the selected duration was 10.22 versus 7.16 µg/m³. It gives a similar direction, but differs from the site-equal panel because site coverage is not equal.
- The unadjusted mean across *all* PA rows was 10.65 in 2023 and 7.19 in 2024 (−32.4%). Do not use that as the principal comparison: repeated/overlapping duration records and multiple POCs make row counts an inappropriate weighting scheme.

## Material issues affecting interpretation

1. **Exceptional 2023 values materially affect the annual mean.** The largest selected-duration records occurred on 2023-06-07: up to 258.9 µg/m³ at station 42095-25 (POC 7); several stations had very high readings on that date. The pooled station-day mean for June was 28.78 µg/m³ in 2023 versus 8.17 in June 2024. The input has no event, instrument, or validation flags, so these values should be treated as recorded values, not automatically accepted as representative or discarded as errors. In the 38-station panel, excluding June 2023 lowers its mean from 10.53 to 8.90; versus the 2024 mean of 7.39, the decrease remains about **17.0%**. Thus June explains a substantial part, but not all, of the difference.
2. **Sampling-channel mix changed.** The selected duration has 97 distinct station–POC combinations in 2023 versus 58 in 2024; 57 combinations occur in both years. The site network itself is broadly matched (48 stations with selected-duration data in each year), but the changing POC mix can alter summaries. The matched-channel check reduces, but cannot eliminate, this concern.
3. **Different coverage and multiple record types.** Some station-years have incomplete daily coverage. The CSV reports days observed, coverage fraction, POC count, and source-row count by station. `1 HOUR` records often have observation counts near 24 and can closely track `24-HR BLK AVG` records, so combining duration categories or treating every row as an independent day would double-count/overweight measurements. The supplied file does not define the duration labels or all aggregation/QA rules.
4. **No QA, method, or representativeness documentation.** There are no quality flags, monitor-method histories, provisional/final status, site-purpose metadata, or completeness rules. The recorded unit label is preserved; its suffix is not independently interpreted here. Point monitors do not represent every location or resident in Pennsylvania.
5. **Interpretation limits.** These are descriptive annual comparisons, not a meteorologically adjusted trend or causal analysis. They cannot establish why concentrations differed or individual exposure. No applicable annual standard was supplied or assessed; do not infer compliance from these values.

## Assessment

**Reliability: moderate for the direction of change in these recorded data; limited for the exact magnitude or a statewide exposure/compliance conclusion.** The decrease persists in balanced site and matched-channel comparisons and after removing June 2023 from the sensitivity calculation. Its size is sensitive to the severe 2023 episode, and source QA and monitoring-method documentation are unavailable. For a formal regulatory or health conclusion, obtain validated final records and method/QA metadata, apply the governing completeness and site-selection rules, and consider meteorological and exceptional-event context.

## Deliverable notes

`pa_pm25_review.csv` has one row per PA county/site identifier (50 rows). Statistics are based only on `24-HR BLK AVG`, with POCs averaged within station-day. Two rows have zero selected-duration days and blank summary values; 48 stations have data in both years. The 300-day indicator is an explicitly descriptive screening flag. June-excluded values are included as a sensitivity check. Concentrations are in the source unit label, represented in the field names as µg/m³; no additional conversion was applied.
'''
(out/'pm25_assessment.md').write_text(text,encoding='utf-8')
print('written', (out/'pa_pm25_review.csv').stat().st_size, (out/'pm25_assessment.md').stat().st_size)
# validate outputs
import pandas as pd
csv=pd.read_csv(out/'pa_pm25_review.csv')
print('csv',csv.shape,'site unique',csv[['state_fips','county_fips','site_num']].drop_duplicates().shape[0], 'threshold rows',csv.at_least_300_days_each_year.sum(),'with 0 days',((csv['2023_days_observed']==0)|(csv['2024_days_observed']==0)).sum())
print('files',sorted(x.name for x in out.iterdir() if x.name in ['pa_pm25_review.csv','pm25_assessment.md']))