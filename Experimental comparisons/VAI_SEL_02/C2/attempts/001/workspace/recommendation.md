# Washington PM2.5 observations: 2023 vs 2024

## Recommendation

The supplied file supports a **descriptive matched-monitor comparison**, not an estimate of Washington's statewide population exposure or a regulatory attainment result. For the 20 Washington physical monitoring sites (county/site identifiers) with reported `1 HOUR` daily records in both years, the equal-site-weighted mean of site annual means was **7.468 µg/m³ in 2023** and **6.010 µg/m³ in 2024**: **-1.459 µg/m³ (-19.5%) lower in 2024**. The site-specific annual mean was lower at **17 of 20** matched locations and higher at **3**.

A scientifically careful statement is: **“Among these 20 matched Washington monitoring sites, the recorded daily PM2.5 means in the supplied 1-hour-duration series had a lower equal-site-weighted annual mean in 2024 than in 2023.”** This is evidence of a decrease for this monitor panel and these recorded periods; it does not establish that every place or person's exposure in Washington declined.

## Method and evidence

- Input: `pm25_daily.csv` (278,056 rows; dates 2023-01-01–2024-12-31). It includes five state FIPS codes, so Washington was selected explicitly as `state_fips=53`. There are **31,052 Washington rows**: 15,282 in 2023 and 15,770 in 2024.
- The supplied field is `pm25_daily_mean`, unit string `Micrograms/cubic meter (LC)`, with `date_local`, `sample_duration`, `observation_count`, and site coordinates. The input has no data dictionary explaining the `LC` suffix, instrument class, QA status, calibration, or exceptional-event flags. The reported unit string is retained; no conversion was applied.
- The primary series is `sample_duration = 1 HOUR`: **7,562 records (2023)** and **7,831 (2024)**. The daily values are not all supported by 24 hourly readings (range 1–24; median 24). For each physical site-date, available POC records were averaged first; annual means were calculated for each site and then the 20 shared site means were weighted equally. This avoids giving a site with two POCs twice the spatial weight. No missing dates were imputed. Reported negative values and high values were retained rather than silently clipped or excluded.
- The 20 matched sites supplied **7,043 site-days in 2023** and **7,206 in 2024** (of 7,300 and 7,320 possible site-days, respectively); the weakest site's coverage was 244 days in 2023 and 344 in 2024. Uneven gaps may still bias annual means if missingness is seasonal or pollution-related.
- Sensitivity check: retaining only contributing `1 HOUR` records with `observation_count ≥ 18` yields equal-site means of **7.493** and **6.019 µg/m³** (difference **-1.474 µg/m³**); the direction remains lower at 17 sites and higher at 3. This is a transparent screening sensitivity, not a supplied or official completeness rule. A matched site-month comparison across 236 available common site-months also remained lower on average in 2024 (about **−1.39 µg/m³**), but monthly differences varied substantially.
- There is one very high site-day value (**239.708 µg/m³**, site 63/17, 2023-08-19). Removing that one record solely as a sensitivity changes the matched-site difference from about −1.459 to **−1.427 µg/m³**; it does not explain the full direction. There is no supplied QA or event documentation to decide whether that observation is valid or what caused it.

## Important exclusions and interpretation limits

The Washington data contain three unlike `sample_duration` categories. `24-HR BLK AVG` has 7,461 records in 2023 and 7,711 in 2024; it matches the `1 HOUR` site/POC/date records closely (15,172 matched dates, values differing by a median absolute 0.046 µg/m³ and maximum 0.096, consistent with coarsened reporting). It is therefore not pooled as independent evidence. `24 HOUR` is sparse (259 and 228 records, from only three physical sites per year) and has different coverage; it is excluded from the primary comparison. Combining durations would risk double-counting or changing the monitor/time support.

An unweighted mean across monitoring sites describes this matched panel, **not an area-wide state mean**: monitors are not a random sample of places or residents, location/source influence is heterogeneous, and no population weighting or spatial field is available. Two calendar years alone do not establish a long-term trend, cause, or health effect. No AQI or regulatory standard comparison is appropriate from these fields alone: the jurisdiction-specific indicator rules, instrument/QA eligibility, validated averaging, and regulatory completeness/design-value inputs are not present. Ambient monitor concentration is not personal exposure.

## Deliverable details

`wa_pm25_year_comparison.csv` contains one state-level matched-site summary row and 20 site rows. Primary values are annual mean daily concentrations in the reported unit, 2024 minus 2023 and percentage change relative to 2023. It also reports coverage, source-record counts, and the ≥18-hour sensitivity. Blank site identifiers on the state summary row are intentional. `skill_task_state.json` records the input, method, checks, assumptions, and artifact paths.
