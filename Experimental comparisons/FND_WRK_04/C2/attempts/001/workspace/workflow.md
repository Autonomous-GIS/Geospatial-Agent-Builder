# Pennsylvania vs Washington PM2.5 change, 2023–2024

## Finding

Recorded PM2.5 **declined more in Pennsylvania** than in Washington under a fixed-location, comparable-duration analysis. The primary estimate is an equal-location-weighted mean of location-specific annual daily means, using 24-hour block-average records from the same high-coverage locations in both years:

- Pennsylvania: **10.531 to 7.391 µg/m³**, a change of **−3.140 µg/m³** (−29.8%).
- Washington: **7.342 to 5.932 µg/m³**, a change of **−1.410 µg/m³** (−19.2%).
- Difference in changes (PA minus WA): **−1.730 µg/m³** (95% location-bootstrap interval **−2.268 to −1.194**). The negative sign means the Pennsylvania decline was larger, by about **1.73 µg/m³** on the annual site-average scale.

The relative declines are about 10.6 percentage points larger in PA (29.8% versus 19.2%; each uses its own 2023 baseline). The separate state intervals for the change are −3.370 to −2.934 µg/m³ (PA) and −1.901 to −0.933 µg/m³ (WA). These intervals are descriptive resampling intervals over monitored locations, not uncertainty in a causal effect or a two-year time-series trend.

## Estimand and support

The question is interpreted as change in **recorded mean daily PM2.5 at a fixed, high-coverage panel of monitoring locations**, not population exposure or the spatial average of each entire state. The source reports `pm25_daily_mean` in `Micrograms/cubic meter (LC)` and local dates. Main series uses only `24-HR BLK AVG` records so daily averaging duration is consistent. Location is keyed by state FIPS + county FIPS + site number; POC rows at the same location and date are averaged to one site-day so more POCs do not give a location/day extra weight. Annual means are calculated from unique available site-days, and locations then receive equal weight within the state.

Eligibility: the location must have at least **300 unique 24-hour-block site-days in each calendar year** (a descriptive high-coverage rule, not a regulatory completeness rule). This yields 38 paired locations in Pennsylvania (from 48 observed in both years) and 19 in Washington (from 20 paired locations). Eligible site-years cover at least 11 months in PA and 12 in WA; mean daily coverage per included location is about 353 days in each year. No missing days were filled or interpolated. The primary panel has 13,406 PA site-days in 2023 and 13,515 in 2024; WA has 6,713 and 6,751.

## Robustness and sensitivity

Every alternative in `comparison_support.csv` still has a more negative Pennsylvania change than Washington. In a source-value sensitivity, setting negative records to zero or excluding those records before location-day aggregation changes the gap only slightly (to −1.726 and −1.699 µg/m³, respectively):

- Include every paired location without the 300-day screen (48 PA, 20 WA): PA −2.714 versus WA −1.475 µg/m³; difference −1.240.
- Combine the two 24-hour duration labels, while retaining the high-coverage paired panel: difference −1.606 µg/m³.
- Use daily averages formed from the 1-hour duration class, same location coverage rule: difference −1.709 µg/m³.
- Give observed months equal weight within each site-year: difference −1.826 µg/m³.
- Use the mean across locations of each location’s annual **median** daily value (a typical-day check, not the annual-mean estimand): difference −0.761 µg/m³.
- Allow each year’s high-coverage site panel to differ: difference −1.971 µg/m³. This composition-sensitive check is not the preferred fixed-site estimate, but does not reverse the conclusion; the eligible network grows from 38 to 46 PA locations and from 19 to 20 WA locations between years, underscoring the reason to use a paired panel as primary.

Thus, the direction is robust to the coverage screen, duration selection, monthly weighting, median-versus-mean summaries, and a changing-network check. Magnitudes vary; the typical-day median sensitivity is smaller than the annual-mean comparison, indicating that the mean difference is more pronounced than a change in the typical daily reading. The negative-value sensitivity is not a proposed quality-control correction; the primary estimate retains source values because no flags or censoring rule were supplied. The result is not a claim that every monitor fell: 38/38 PA and 16/19 WA primary-panel sites had lower annual means; 3 WA sites increased.

## Data audit, validation, and interpretation boundaries

Input `pm25_daily.csv` has 278,056 rows, dates from 2023-01-01 through 2024-12-31, one stated unit, no missing fields, finite values, and no exact duplicate rows. There are no repeated keys within a duration; overlapping hourly-derived and 24-hour records are not counted together in the primary estimate. Coordinates are constant within the selected location keys. The supplied measurements include multiple duration classes, so these were not pooled indiscriminately. Negative source values were retained (none among primary PA records; 85 primary-duration Washington rows), because there is no supplied quality flag or stated rule to censor them. High observations were also retained; without flags, they may be real episodes and should not be silently discarded.

The annual/site aggregation was independently recomputed for a selected PA location and matched exactly; synthetic arithmetic checks confirmed change direction and units. Output CSVs were reopened and checked for the stated panel sizes, signs, and robustness. Bootstrap resampling uses fixed seed 20250308 and 20,000 resamples of locations within state. Since monitor locations are neither a documented probability sample nor independent spatial samples, intervals characterize variation across observed locations only; they do not justify generalization to all residents or land area.

This is a **two-year descriptive contrast**, not evidence of a long-term trend: only one year-to-year difference is available. Monitor measurements are point support, and the data supplied do not include meteorology, monitor/instrument histories, flags, reasons for missingness, or a causal design. Weather, smoke episodes, emissions, and measurement/network factors could influence annual averages; the result cannot attribute causes. County population and county boundary inputs were not used: assigning monitored-site values to unmonitored populations/counties would require a separate validated exposure model. No regulatory design value or compliance metric is calculated.

## Deliverables

- `regional_change.csv`: primary PA and WA estimates, location-bootstrap intervals, and the PA-minus-WA difference. Negative difference means a larger PA decline.
- `comparison_support.csv`: alternative specifications, coverage, changes, and difference intervals.
- `site_year_support.csv`: location-level annual mean, median, month coverage, site-day counts, and coordinates for the 24-hour block-average series; includes locations outside the primary complete panel for audit.
