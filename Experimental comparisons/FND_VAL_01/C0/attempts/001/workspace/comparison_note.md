# Maricopa County population reconciliation

## Result

Summing the supplied tract-level `total_population_est` values for Maricopa County (county FIPS 013) gives **4,559,748** across **1,009** tracts. The separately supplied 2024 county population estimate is **4,673,096**. The tract sum is **113,348 lower** (tract sum minus county estimate = **-113,348**, or **-2.43%** of the county estimate); equivalently, the tract sum is **97.57%** of the county estimate.

## Checks and method

- Selected ACS rows by Arizona state FIPS 04 and Maricopa County FIPS 013; summed `total_population_est` without weighting or rounding individual tract records.
- The selected data contain 1,009 records and 1,009 unique tract GEOIDs. The supplied GeoPackage contains 1,009 Maricopa tract features, and its GEOID set exactly matches the selected ACS tract GEOID set.
- There are no missing tract population values. The 12 records with a value of zero were retained in the sum.
- The county comparison record is GEOID 04013 in `county_population.csv`; its field is explicitly named `population_2024`.

## Comparability assessment

The figures are **geographically aligned and suitable for a high-level reconciliation**: the tract sum covers the same set of Maricopa County tract GEOIDs represented in the supplied tract geography, and the county figure is for Maricopa County. They are **not demonstrably time-aligned or methodologically identical**. The county input labels its number as a 2024 population estimate, while the tract CSV identifies its measure only as an estimate (`total_population_est`) and provides no ACS vintage, reference period, or methodology metadata. Thus this difference should be treated as a reconciliation gap—not evidence of a data error or a like-for-like estimate discrepancy for a known common date. Confirm the tract estimate vintage/reference period and the county estimate's source and reference date before interpreting the gap as population change or using it as a formal accuracy test.
