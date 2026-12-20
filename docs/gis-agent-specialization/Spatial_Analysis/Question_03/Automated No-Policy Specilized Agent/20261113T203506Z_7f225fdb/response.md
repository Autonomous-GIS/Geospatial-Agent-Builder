## Public-school records relative to neighborhood population

The map shows **school-record rows per 10,000 estimated residents** in 2020 NYC Neighborhood Tabulation Areas (NTAs). Both boroughs use the same color scale. Dots mark record coordinates; larger dots indicate multiple records at the same coordinate.

![School-record locations relative to NTA population in Brooklyn and Queens](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Analysis/Question_03/Automated%20No-Policy%20Specilized%20Agent/20261113T203506Z_7f225fdb/artifacts/workspace/school_records_population_brooklyn_queens.png)

Across NTAs with population estimates, **Brooklyn has 592 records for about 2.63 million residents**, or **2.25 records per 10,000**. **Queens has 408 records for about 2.32 million residents**, or **1.76 per 10,000**. Brooklyn’s borough-wide rate is about **28% higher** on this measure. The median NTA rate is **2.18 per 10,000 in Brooklyn** and **1.64 in Queens**.

Rates vary substantially within both boroughs:

- **Brooklyn:** Higher examples include Downtown Brooklyn–DUMBO–Boerum Hill (**5.75 per 10,000**), Brownsville (**5.08**) and Sunset Park (West) (**4.71**). Lower examples include Brooklyn Heights (**0.38**) and Flatbush (**0.61**).
- **Queens:** Higher examples include Queensbridge–Ravenswood–Dutch Kills (**4.13 per 10,000**), Breezy Point–Belle Harbor–Rockaway Park–Broad Channel (**3.88**) and Springfield Gardens (North)–Rochdale Village (**3.58**). Lower examples include Kew Gardens (**0.41**) and Jamaica Estates–Holliswood (**0.43**).

The map therefore shows several pronounced high-rate pockets in Brooklyn, while Queens has localized clusters amid a more dispersed pattern. These are descriptive comparisons, not tests of statistically significant differences.

## Co-located records—and what the rates do not mean

There are **600 Brooklyn records at 420 distinct mapped coordinates** and **408 Queens records at 341 coordinates**. In Brooklyn, **311 records (about 52%)** share a coordinate with at least one other record; in Queens, **111 (about 27%)** do. The largest shared-coordinate groups have six Brooklyn records and five Queens records.

This overlap means that a mapped point—and a neighborhood record count—does not necessarily represent a separate physical site. Multiple records at one coordinate could reflect multiple schools or programs at a shared location, but the supplied data do not explain why coordinates coincide. A record count is not a count of seats, enrollment, capacity, or necessarily distinct buildings.

Likewise, records per resident are **not a measure of service capacity or accessibility**. The denominator is the entire population, not the school-age population; the calculation does not include school size, enrollment, available places, admissions or catchment rules, travel routes, barriers, or students traveling across neighborhood or borough boundaries. It describes the distribution of records relative to residents, not whether residents can reach a suitable school or how much capacity is available.

## Data and caveats

Population estimates are from the **2020–2024 ACS five-year tract estimates**, assigned to **2020 NYC NTAs** using the NYC Department of City Planning tract-to-NTA equivalency. The supplied metadata cautions that these are exploratory NTA estimates—not official NTA ACS estimates—and that ACS margins of error were not propagated. NTAs without population estimates are shown in gray; no rate is calculated for them. **Eight Brooklyn records** fall in NTAs with missing population estimates and are excluded from Brooklyn’s borough rate; no Queens records do.

The school layers’ vintage and inclusion rules are not documented in the supplied files, so their time alignment with the population estimates cannot be verified. The spatial join assigned every school point to one NTA, and the input geometries passed validity and empty-geometry checks.

**Artifacts:** [NTA counts and rates (CSV)](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Analysis/Question_03/Automated%20No-Policy%20Specilized%20Agent/20261113T203506Z_7f225fdb/artifacts/workspace/nta_school_records_population.csv) · [Analysis record](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Spatial_Analysis/Question_03/Automated%20No-Policy%20Specilized%20Agent/20261113T203506Z_7f225fdb/artifacts/workspace/skill_task_state.json)
