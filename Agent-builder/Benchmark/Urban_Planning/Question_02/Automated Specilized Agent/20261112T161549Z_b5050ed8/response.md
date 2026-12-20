## The allocation rule changes the neighborhood pattern substantially

Both supplied scenarios distribute **12,000 hypothetical units** across the same **50 supplied 2020 NTA polygons**. The population-proportional scenario follows the supplied area-weighted 2024 ACS population estimates; the equal scenario gives every NTA **240 units**.

| Across the 50 NTAs | Population-proportional | Equal per NTA |
|---|---:|---:|
| Units per NTA | 0 to about 580 | 240 each |
| Variation in unit counts (CV) | 0.72 | 0 |
| Gini of unit counts | 0.406 | 0 |
| Share of units in the 10 highest-allocation NTAs | 39.1% | 20.0% |

These are measures of **allocation-count variation**, not housing need or equity. Comparing the two scenarios, about **3,600 unit-equivalents—30% of the total—would be assigned to different NTAs**. The equal scenario allocates more than the proportional scenario in 20 NTAs and less in 30.

## Where the difference appears

The population-proportional scenario puts more units in higher-population NTAs. For example, Soundview-Bruckner-Bronx River falls from about **580 to 240** under equal allocation (−340); Concourse-Concourse Village falls from **579 to 240** (−339); and Williamsbridge-Olinville from **493 to 240** (−253).

Equal allocation raises counts in lower-population NTAs. Among populated areas, Hunts Point rises from about **121 to 240** (+119), and Westchester Square from **125 to 240** (+115). Some of the largest increases are in very low-population areas: Bronx Park rises from about **0.3 to 240**, and Soundview Park from **0.9 to 240**.

That last pattern is an important limitation of allocating equally across *all* supplied NTAs: **8 have zero estimated residents**, yet each receives 240 units in the equal scenario—**1,920 units total, or 16% of the scenario**. Those NTAs include parks, islands, and cemetery areas. This is an allocation result, not evidence that housing could be built there; eligibility and capacity would need to be assessed separately.

The [shift map](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Urban_Planning/Question_02/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/bronx_allocation_shift_map.png) shows equal minus population-proportional units: blue areas receive more under equal allocation, red areas fewer. The [NTA comparison table](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Urban_Planning/Question_02/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/bronx_allocation_comparison.csv) contains the neighborhood-level values.

**Interpretation limits:** These are illustrative allocation scenarios, not forecasts, zoning conclusions, or parcel-capacity estimates. The population-proportional scenario contains fractional unit counts, so implementation as whole units would require a rounding rule. I also retained the supplied record **QN0151, Rikers Island**: it appears in all three supplied files and is labelled Bronx there, though its code makes inclusion worth confirming if the intended boundary is BX-coded NTAs only.
