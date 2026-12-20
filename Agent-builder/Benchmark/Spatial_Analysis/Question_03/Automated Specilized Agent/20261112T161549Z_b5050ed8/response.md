## Distribution relative to population

I assigned each supplied school point to its NTA and compared record counts with the available estimated **all-age population**. The borough comparison uses only records and population in NTAs with valid population denominators: eight Brooklyn records are in NTAs with no population estimate; Queens has none.

| Borough | Records in the comparison | Estimated population | Records per 10,000 residents |
|---|---:|---:|---:|
| Brooklyn | 592 of 600 | 2,631,580 | **2.25** |
| Queens | 408 of 408 | 2,323,052 | **1.76** |

Thus, the population-matched rate is about **28% higher in Brooklyn**. This is a descriptive comparison, not a measure of school places per resident.

Within Brooklyn, higher rates appear in several areas: Downtown Brooklyn–DUMBO–Boerum Hill (**5.75 records per 10,000**), Brownsville (**5.08**), Sunset Park (West) (**4.71**) and East New York–New Lots (**4.07**). Lower-rate examples include Brooklyn Heights (**0.38**), Flatbush (**0.61**) and Flatlands (**0.65**).

Queens has prominent local concentrations despite its lower borough-wide rate: Queensbridge–Ravenswood–Dutch Kills (**4.13**), Breezy Point–Belle Harbor–Rockaway Park–Broad Channel (**3.88**), Springfield Gardens (North)–Rochdale Village (**3.58**) and Sunnyside (**3.41**). The map also shows relatively high rates around Jamaica Hills–Briarwood and the Rockaways.

![Brooklyn and Queens: NTA school-record rates and point locations](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Analysis/Question_03/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/brooklyn_queens_school_population_map.png)

## Co-located records and interpretation

Exact-coordinate co-location is common, especially in Brooklyn: **311 of 600 records** share coordinates with another record, across 131 repeated-coordinate groups; the largest group has six records. In Queens, **111 of 408** are in 44 such groups, with up to five at a coordinate. ATS identifiers are unique, so these are distinct records, but multiple schools or programs may share a building or campus. Collapsing identical coordinates would leave 420 coordinate locations in Brooklyn and 341 in Queens—**not** a verified count of separate facilities.

Accordingly, record density is not service capacity or accessibility. The data do not provide seats, enrollment, operating status, grade/program eligibility or student demand. The denominator is all residents, not school-age children; and proximity alone would not establish access without eligibility and travel-route information.

The supplied population metadata identifies 2020–2024 ACS five-year tract estimates assigned to 2020 NTAs. It cautions that these are not official ACS NTA estimates and that ACS margins of error were not propagated. School-record source and vintage are not documented in the supplied files. The analysis is therefore descriptive and its temporal alignment and population-rate uncertainty are unverified.

**Artifacts:** [NTA-level counts and rates](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Analysis/Question_03/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/brooklyn_queens_nta_school_population.csv) · [borough summary](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Analysis/Question_03/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/borough_summary.csv).
