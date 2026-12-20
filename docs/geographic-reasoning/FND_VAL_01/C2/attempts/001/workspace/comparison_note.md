# Maricopa County population comparison

## Result

The supplied tract table sums to **4,559,748** across **1,009** Maricopa County census-tract records. The separately supplied county estimate is **4,673,096** for 2024 (the year indicated by its field name). The tract sum is **113,348 lower**, a difference of **-2.426%** relative to the county estimate; it equals **97.574%** of that estimate.

This is a descriptive comparison, **not a reconciled or adjusted population total**. No scaling, averaging, or redistribution was applied. The unadjusted difference is retained in `population_reconciliation.csv`.

## Comparability assessment

- **Geography:** The tract records are selected by Arizona/Maricopa FIPS (04/013). There are 1,009 unique tract GEOIDs. The supplied tract GeoPackage contains 1,009 Maricopa polygons; all 1,009 tract GEOIDs match one-to-one between the table and geometry, with no unmatched GEOIDs. This supports tract-record coverage consistency within the supplied files, but does not by itself establish boundary vintage or county-boundary equivalence.
- **Time:** The county column is labeled `population_2024`. The tract file has no reference year, ACS period, or release/vintage metadata in the supplied table. Their temporal alignment therefore cannot be verified.
- **Population concept and method:** The tract field is `total_population_est`; the county field is `population_2024`. Neither input documents in the supplied files the exact population universe, estimation method, coverage/exclusions, or uncertainty. It is not established that the two totals measure the same population concept, so the discrepancy should not be interpreted as an error or as population change.
- **Decision:** Keep both source values side by side. No defensible basis was supplied to designate one as a control or to blend them. Selecting a comparable authoritative total would require the tract estimate's reference period/vintage and population definition, plus corresponding metadata/methodology for the county estimate.

## Method and checks

Filtered tract rows using state FIPS 4 and county FIPS 13, verified unique/non-null GEOIDs and finite nonnegative population values, and directly summed `total_population_est`. Selected the unique county row by FIPS and used `population_2024`. The tract-to-geometry join was checked by zero-padded 11-digit GEOID; polygons were nonempty and valid. No geometric area allocation was needed because the compared tract estimates are already tabulated for tract areas. Population counts are retained as integers as supplied.

The CSV includes the source fields, counts, totals, signed difference, percentage difference (denominator: county estimate), metadata limitations, and method/status. The calculated difference is arithmetic only; no uncertainty interval or empirical accuracy assessment is available from these inputs.
