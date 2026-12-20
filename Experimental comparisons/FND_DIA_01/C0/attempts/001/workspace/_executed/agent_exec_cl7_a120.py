from pathlib import Path
import os
W=Path(os.environ['AGENT_WORKSPACE'])
text='''# Miami-Dade County tract income ranking — audit

## Result and method

`income_ranking.csv` contains all **707** Miami-Dade County tract records in the supplied Florida estimates table (`state = 12`, `county = 86`, i.e. Florida county FIPS 086), sorted by `median_household_income_usd_est` from highest to lowest. Of these, **690** have an income estimate and receive a rank; **17** have no estimate and are retained at the end with a blank rank. Ranks are competition ranks: equal reported estimates share a rank, and the next rank skips the tied positions (for example, four records at rank 1 are followed by rank 5). Ties are ordered by GEOID for reproducible display only; GEOID order does not imply a difference in income.

The ranked reported estimates range from **$7,969 to $250,001**; their median is **$73,093**. The top four records all report $250,001. The CSV also carries the supplied total population estimate and a `reliability_screen` field; neither is used to alter the income ordering.

## Reliability assessment

**Treat this as a descriptive ordering of point estimates, not a statistically validated ordering of true tract incomes.** The input provides estimates but no margins of error (MOEs), standard errors, confidence intervals, survey vintage, source table identifier, or metadata describing the estimate methodology. As a result, uncertainty intervals and tests of whether two tract estimates differ cannot be calculated from these files. Close ranks—especially neighboring tracts with similar estimates—may readily reverse once sampling uncertainty is considered. Large point-estimate differences are more informative descriptively, but are not formal evidence of statistically significant differences.

Specific cautions visible in the inputs:

- **17 estimates are missing.** They are unranked, not treated as zero. Nine of these tracts have a supplied total population estimate of zero.
- **Four estimates equal $250,001.** This repeated upper value is consistent with an upper-code/cap in an income statistic, but the supplied files do not document the convention. These records cannot be meaningfully ordered among themselves, and their actual incomes could exceed the displayed amount.
- **Six of the 690 ranked tracts have total population below 1,000** (one below 100). This is only a warning proxy: total population is not the number of households sampled and cannot substitute for an MOE or sample size. The CSV flags these cases without claiming to quantify uncertainty.
- **Eleven reported income values are tied across 24 records.** Some ties may reflect rounding as well as genuinely equal displayed estimates; the files do not establish which.

The estimates are in the supplied USD-named field, but the input does not identify the dollar year or survey period. Do not interpret these as current-year dollars or assume a particular ACS release/vintage without source metadata. The attached tract geometry file was used only for a geography cross-check, not for ranking.

## Checks performed

- Filtered the statewide estimates table by state and county FIPS, and verified 707 county rows with 707 unique GEOIDs.
- Matched all 707 county GEOIDs to the corresponding county features in `tracts_fl.gpkg`; no county GEOIDs were missing from either side.
- Confirmed the output has 707 rows and unique GEOIDs; 690 nonmissing income values are sorted nonincreasingly, and all 17 missing income values have blank ranks.
- Kept the source point estimates as given; no imputation, smoothing, currency conversion, or MOE-based adjustment was applied.

## CSV columns

- `rank`: competition rank on the reported point estimate; blank where the estimate is missing.
- `GEOID`, `tract_name`: tract identifier and supplied name.
- `median_household_income_usd_est`, `total_population_est`: supplied estimates.
- `reliability_screen`: screening note only. `NO_FLAG_FROM_SUPPLIED_FIELDS_MOE_UNAVAILABLE` means no flag was triggered by the limited fields—not that the estimate or rank is confirmed reliable. The $250,001 marker is explicitly described as *possibly* top-coded.
'''
(W/'ranking_audit.md').write_text(text,encoding='utf-8')
print('wrote', (W/'ranking_audit.md').stat().st_size, 'bytes; csv', (W/'income_ranking.csv').stat().st_size)