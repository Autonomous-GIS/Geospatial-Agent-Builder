## Comparable park-property coverage maps

The side-by-side maps use **the same percentage classes and colors** for Brooklyn and Queens. The measure is the supplied `park_property_fraction`, shown as a percent of each NYC 2020 Neighborhood Tabulation Area (NTA).

![Brooklyn and Queens mapped park-property coverage](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Cartography/Question_02/Automated%20Specilized%20Agent/20261112T153053Z_09301391/artifacts/workspace/park_property_coverage_brooklyn_queens.png)

- [PNG map](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Cartography/Question_02/Automated%20Specilized%20Agent/20261112T153053Z_09301391/artifacts/workspace/park_property_coverage_brooklyn_queens.png)
- [PDF map](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Cartography/Question_02/Automated%20Specilized%20Agent/20261112T153053Z_09301391/artifacts/workspace/park_property_coverage_brooklyn_queens.pdf)
- [Coverage values for all 151 neighborhoods (CSV)](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Cartography/Question_02/Automated%20Specilized%20Agent/20261112T153053Z_09301391/artifacts/workspace/park_property_coverage_by_neighborhood.csv)

## Where mapped coverage is relatively limited

Using **below 5%** as a descriptive screening threshold—not an official access standard—coverage is below that level in **41 of 54 Brooklyn** and **40 of 60 Queens** NTAs with at least 100 estimated residents.

The lowest-coverage examples are:

- **Brooklyn:** Flatbush (**0.07%**), East Flatbush–Erasmus (**0.16%**), Borough Park (**0.23%**), Midwood (**0.36%**), Madison (**0.59%**) and Bensonhurst (**0.61%**).
- **Queens:** Sunnyside Yards (North) (**0%**, with 344 estimated residents), Richmond Hill (**<0.01%**), Sunnyside (**0.19%**), Astoria (Central) (**0.25%**), Woodhaven (**0.52%**) and East Flushing (**0.61%**).

For additional context, the unweighted median coverage among NTAs with at least 100 estimated residents is **2.83% in Brooklyn** and **2.53% in Queens**.

## What this establishes about residents’ access

The supplied data show **how much of each neighborhood’s land area is recorded as park property**. They can identify neighborhoods with a small mapped park-property footprint, but they do **not** establish whether residents can readily use parks. The source semantics explicitly say accessibility was not independently confirmed. The data do not measure distance to entrances, routes or barriers, park quality, hours, or capacity; residents may also use parks across neighborhood boundaries. Large park tracts can have high coverage without showing how accessible they are to nearby residents.

The population figures are context, not a direct access measure: the supplied metadata describes them as exploratory tract-to-NTA estimates, not official NTA estimates, and says ACS margins of error were not propagated. The park-property layer does not state a reference date. I checked the neighborhood joins and mapped values against the supplied files; the population values align across all 151 Brooklyn and Queens NTAs.
