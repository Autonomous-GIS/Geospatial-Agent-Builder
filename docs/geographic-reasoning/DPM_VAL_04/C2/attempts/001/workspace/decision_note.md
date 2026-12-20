# Pinal County tract income-comparison eligibility audit

**Rule.** The geographic universe is the 95 Arizona tract records with state FIPS 04 and county FIPS 021 in `tracts_az.gpkg`; GEOID is the one-to-one join key. A tract is eligible when its joined `median_household_income_usd_est` is finite and nonnegative. This is a data-availability rule, not a quality/reliability test. No zero-to-missing or sentinel recoding was applied. Population comes from `total_population_est`; land area is source `ALAND` (assumed square metres). Population and land area are coverage denominators, not eligibility criteria.

| Status | Tracts | Tract population estimate | Land area (km²) |
|---|---:|---:|---:|
| Eligible | 94 | 465,438 | 13,898.807 |
| Excluded | 1 | 3,568 | 0.822 |
| Total universe | 95 | 469,006 | 13,899.630 |

Eligible coverage is **98.95% of tracts**, **99.24% of tract population estimates**, and **99.9941% of land area** (ALAND, not total land-and-water area). The excluded tract(s): 04021000903. The exclusion has 3,568 estimated residents and 0.822 km² of land. High aggregate population coverage does not imply uniform geographic coverage; the excluded tract is a specific spatial gap and could matter to comparisons involving its community. Do not infer its income from neighboring tracts.

**Limits.** Inputs provide no income estimate for the excluded tract and no stated ACS vintage, source/error margins, collection design, or definition of the intended comparison. Counts and coverage therefore describe these supplied tract records only; the population percentage is a tract-population-weighted coverage proxy, not the share of individuals with measured household income. No income values were imputed, and this audit does not assess estimate precision, representativeness, or comparability across years. `results.csv` lists every tract and its status.
