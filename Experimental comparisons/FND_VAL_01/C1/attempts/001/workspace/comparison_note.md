# Maricopa County population comparison

## Result

The sum of the tract-level `total_population_est` values for Maricopa County is **4,559,748** across **1,009** tracts. The separately supplied county estimate (`population_2024`) is **4,673,096**. The tract sum is **113,348 lower** (tract sum minus county estimate: **-113,348**), or **-2.43%** relative to the county estimate. The tract sum is **97.57%** of the county estimate.

This is a direct comparison; neither source was scaled or otherwise adjusted to make the totals agree.

## Comparability assessment

- **Geography:** Both records identify Maricopa County, Arizona (county GEOID **04013**). The tract table contains 1,009 unique tract records. Its GEOIDs match all 1,009 Maricopa tract GEOIDs in the supplied tract boundary file, with no unmatched IDs in either direction. This supports geographic coverage/alignment with the provided boundaries; the geometries were not used to allocate or change the totals.
- **Measure:** The tract field is named `total_population_est`, which is consistent with a tract total-population estimate. The county field is `population_2024`. Both appear to represent population counts, but the supplied files do not document population universe or estimation methodology sufficiently to establish that they use identical definitions.
- **Time:** The county field explicitly refers to 2024. The tract file is named `acs_az.csv`, but contains no reference year or ACS period in the supplied fields/metadata. Therefore, it cannot be confirmed that the tract estimates refer to 2024 or the same population reference date. If they are ACS period estimates, their period and estimation basis may differ from a single-year county estimate.
- **Interpretation:** The **113,348 (2.43%)** gap is a descriptive discrepancy, not evidence by itself that either source is wrong. Differences may reflect reference period, methodology, population universe, or source uncertainty. Since these dimensions are not fully documented, the totals should not be treated as strictly like-for-like or forced to agree without choosing and documenting a control source and a defensible adjustment rationale.

## Checks and method

Filtered tract records to state FIPS **04** and county FIPS **013**, summed `total_population_est`, and compared it with the unique county record for GEOID **04013**. The tract records have no duplicate GEOIDs or missing population values; the tract sum is 4,559,748. No boundary-based interpolation, benchmarking, or rounding adjustment was applied. The accompanying CSV contains the numerical comparison and coverage diagnostics.
