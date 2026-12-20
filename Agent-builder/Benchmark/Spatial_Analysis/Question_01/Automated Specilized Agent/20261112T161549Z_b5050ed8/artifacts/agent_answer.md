## Strongest relative deficit flags

The clearest **relative mapped-property shortfalls** are in Flatbush, East Flatbush–Erasmus, Borough Park, Midwood, Bensonhurst, and East Flatbush–Rugby. Each ranks among the 10 lowest of 54 population-bearing Brooklyn NTAs on **both** mapped property area per resident and the share of NTA area within 400 m of a supplied property footprint.

| NTA | Estimated residents | Mapped property area | Property area as share of NTA | Property m² per resident | NTA area within 400 m* |
|---|---:|---:|---:|---:|---:|
| Flatbush | 65,759 | 1,501 m² | 0.07% | 0.02 | 57.1% |
| East Flatbush–Erasmus | 42,375 | 2,961 m² | 0.16% | 0.07 | 56.9% |
| Borough Park | 89,673 | 8,714 m² | 0.23% | 0.10 | 39.6% |
| Midwood | 49,291 | 10,799 m² | 0.36% | 0.22 | 55.5% |
| Bensonhurst | 94,498 | 27,332 m² | 0.61% | 0.29 | 52.3% |
| East Flatbush–Rugby | 36,352 | 19,110 m² | 0.76% | 0.53 | 47.6% |

The six NTAs have about **378,000 estimated residents combined**. For comparison, the median among the 54 NTAs with at least 100 estimated residents is **1.34 property m² per resident**, **2.83% of NTA area** in mapped property, and **91.9% of NTA area within 400 m**.

\*This is the share of an NTA polygon within a straight-line buffer of a property footprint—not the share of residents near a property.

**Other NTAs merit a more qualified flag.** Sunset Park (East)–Borough Park (West), Flatbush (West)–Ditmas Park–Parkville, Madison, and East Flatbush–Remsen Village have relatively low property area per resident, but their 400 m proximity results are less consistently low. Their signal is more clearly about mapped property stock than short-range geographic coverage.

## Strength and limits of the evidence

The property-stock comparison provides **strong descriptive evidence of relative shortfalls**: the six leading NTAs are low on both property area per resident and property area as a share of their geography. The proximity measure also points to a short-range geographic gap. At 300 m and 500 m, all six remain below the corresponding populated-NTA medians. At 800 m, coverage is 88.7% in Borough Park and 98.2–100% in the other five, so the apparent gap narrows at the broader distance.

These results do **not** establish that residents lack public access. The proximity calculation is area-weighted, not population-weighted; it uses straight-line distance to property polygons and does not account for residents’ locations within an NTA, routes, barriers, entrances, operating hours, eligibility, capacity, amenities, or condition. The supplied metadata identifies the footprints as NYC Parks property/acquisition and says public accessibility is not certified. I used the supplied footprints as provided rather than filtering the `mapped` field, whose status values are not defined in the supplied evidence.

The population denominators are 2020–2024 ACS estimates aggregated to 2020 NTAs via a tract-to-NTA crosswalk; they are exploratory, and ACS margins of error were not propagated. Of the 69 NTAs, 54 have at least 100 estimated residents, 14 have no population estimate, and one has an estimate of 14; the latter were not used in the per-resident ranking.

As an internal check, the supplied property-area summaries agreed with areas recomputed from the footprints to within about **0.064% relative difference per NTA**. This supports the consistency of the area calculations, not the completeness of the inventory or the existence of public access.

The all-NTA screening table, including 300, 400, 500, and 800 m proximity measures, is saved at `Workspace/brooklyn_park_property_screen.csv`.
