from pathlib import Path
import os
text='''# Recommendation: comparing Washington PM2.5 observations in 2023 and 2024

## Bottom line

The supplied file supports a **descriptive, monitor-network comparison**, not a claim that statewide population exposure or air quality changed by a known amount. Using only Washington (state FIPS 53), consistently selecting records labeled `24-HR BLK AVG`, and comparing locations present in both years, the equally weighted mean of station annual means was **7.448 µg/m³ in 2023** and **5.974 µg/m³ in 2024**. That is a difference of **−1.475 µg/m³ (−19.8%)**. Seventeen of the 20 matched locations had a lower annual mean in 2024; the median paired station change was **−1.618 µg/m³**.

A careful statement is: *“Among the 20 Washington monitoring locations with `24-HR BLK AVG` records in both years, the equally weighted mean of location-level annual daily means was lower in 2024 than in 2023.”* Do not turn this into “Washington residents’ exposure fell 19.8%,” a causal claim, or a long-term trend.

## What was calculated

- Read `pm25_daily.csv`; selected rows with `state_fips=53` and dates in 2023 or 2024. The file also contains four other states, which were excluded.
- Used the common reported unit, `Micrograms/cubic meter (LC)`, and only `sample_duration=24-HR BLK AVG`. Rows labeled `1 HOUR` or `24 HOUR` were not pooled with these: a common column name does not make different reported durations interchangeable.
- Defined a monitoring location by state, county, site number, and coordinates. (Site numbers alone are not unique in this file.) Where multiple POCs reported for the same location and date, averaged those records to one location-day first. Then averaged available location-days within each year. This avoids counting multiple POCs as independent locations or giving a location extra weight merely for duplicate same-day records.
- Compared annual means for the **20 locations observed in both years**, giving each location equal weight in the overall summary. The CSV contains one row per location, including unmatched locations for transparency, and a final `summary` row for the matched cohort. Its day counts are counts of location-day means after POC aggregation.
- The dataset has 21 distinct location keys in 2023 and 22 in 2024; 20 are shared. One 2023 location and two 2024 locations are not paired and are not included in the matched-cohort difference. The matched locations contribute 6,956 location-days in 2023 and 7,099 in 2024.

## Interpretation and cautions

This is a comparison of **recorded monitoring data**, not a spatially representative statewide estimate. Equal location weighting is transparent and prevents high-frequency sites from dominating, but it does not represent population-weighted exposure or every part of Washington. The observed network is not a random sample of residents or land area, and the unmatched sites show that coverage changed. Even at matched locations, the numbers of observed days differ; the calculation uses available days and does not impute missing days.

The input contains no QA/validity flags, method-change history, or information sufficient to verify that instruments and operating procedures remained comparable. It also includes negative daily values in the chosen duration (58 negative location-days in the matched cohort in 2023 and 22 in 2024) and very high daily values. Negative concentrations are not physically meaningful as ambient mass concentrations, but may reflect measurement/processing artifacts; they were retained rather than silently clipped or dropped because this file supplies no validity flags. Episodic high days can materially affect an arithmetic annual mean. Review flagged/exceptional observations against authoritative QA-qualified records before using the result for a formal assessment.

Daily readings are temporally correlated, and locations are not independent replicates of the state. Therefore a conventional test treating thousands of daily records as independent would overstate evidence. This two-year descriptive contrast alone does not identify why the readings differ (for example, meteorology, wildfire smoke, emissions, or monitoring changes), establish a durable trend, or estimate health impacts. For a regulatory or causal conclusion, obtain QA-qualified data and monitor/method metadata, assess completeness and exceptional events under the applicable protocol, and analyze longer time series with seasonality and temporal dependence addressed.

## Deliverable

`wa_pm25_year_comparison.csv` includes station-level 2023/2024 means, medians, maximum observed daily values, location-day counts, negative-day counts, paired change and percent change. Unmatched station rows have the unavailable year's fields blank. The final summary row reports the matched-location means with equal station weights; the percent change is the ratio of those two cohort means, not the average of station-specific percentages. Values are in µg/m³.
'''
p=Path(os.environ['AGENT_WORKSPACE'])/'recommendation.md'; p.write_text(text)
print(p, p.stat().st_size)
