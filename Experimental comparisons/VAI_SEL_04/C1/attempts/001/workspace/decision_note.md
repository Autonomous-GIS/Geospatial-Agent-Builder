# 2024 Allegheny County PM2.5 site summary

## Decision

The supplied file contains records for 8 Allegheny County site(s) in 2024. **Below 75% calendar-day coverage:** 42-003-0067 (113/366, 30.87%), 42-003-1008 (106/366, 28.96%). Treat these sites as failing this simple annual coverage screen, not as automatically invalid under a particular monitoring program. Sites at or above 75% pass only this screen; none is thereby certified for regulatory or other formal reporting.

## Method and interpretation

Coverage is the number of local calendar dates with at least one numeric, finite `pm25_daily_mean`, divided by 366 expected dates (2024-01-01 through 2024-12-31, inclusive). Missing/non-numeric/infinite values do not count. The annual mean, median, minimum, and maximum are calculated from one value per site-date; where multiple records/POCs occur on a date, their arithmetic mean is used to avoid counting a date multiple times. Concentrations are in the supplied units, micrograms per cubic meter (LC). FIPS 42/003 was cross-checked against the supplied county geography.

## Reporting caveat

The source has no QA flags, operating status, explicit expected sampling schedule, or regulatory completeness metadata. Calendar-day coverage may understate availability for intentionally intermittent (e.g., scheduled filter) samplers. Conversely, passing 75% of days does not establish validity or formal reportability: the applicable schedule, quality controls, quarterly/seasonal criteria, and governing reporting rule were not provided. Therefore the CSV's reporting fields are screening labels only, and annual concentrations are descriptive observed-data summaries—not certified annual design values. Missing days were not imputed as zero. See `analysis.py` for the reproducible calculation.
