## Planning question and decision context

How much does the Bronx-wide pattern of **12,000 hypothetical new housing units** change when the allocation rule changes? The supplied scenarios cover **50 Bronx 2020 Neighborhood Tabulation Areas (NTAs)**: one allocates units in proportion to estimated residents; the other assigns the same number to every NTA.

## Data and method

I compared the supplied scenario GeoPackages by NTA identifier and checked them against the supplied Bronx NTA boundaries. All 50 NTAs matched across files, and both scenarios total 12,000 units.

The equal scenario assigns **240 units per NTA**. The population-proportional scenario allocates each NTA a share of 12,000 based on its supplied estimated-resident count. The scenario metadata describes that population as area-weighted 2024 ACS estimates, but does not provide enough source detail to independently verify the estimates.

## Results and geographic implications

The distribution is **highly sensitive** to the allocation rule:

- **Population-proportional** allocations range from **0 to about 580 units per NTA**. The largest allocations are Soundview–Bruckner–Bronx River (about 580), Concourse–Concourse Village (579), Williamsbridge–Olinville (493), and Mott Haven–Port Morris (483).
- **Equal-per-NTA** assigns 240 units to each area, whatever its population. The five largest NTAs by population receive 21.6% of units under the proportional scenario, compared with 10% under equal allocation.
- In the **20 NTAs below the Bronx mean population**, estimated residents sum to about 140,453—roughly 10% of the supplied Bronx total. They receive about **1,200 units proportionally** but **4,800 under equal allocation**. That is a shift of roughly **3,600 units** toward these lower-population NTAs.
- Eight NTAs have **zero estimated residents** in the supplied data. Equal allocation assigns them **1,920 units in total**; the proportional scenario assigns them zero. These include North & South Brother Islands, Hart Island, and NTAs named for parks or cemetery areas.

Thus, equal allocation shifts a large share of the hypothetical units away from the most populous neighborhoods and into smaller-population areas, including special-purpose geographies. The zero-resident allocations are a consequence of the rule—not evidence that those areas have housing capacity.

## Sensitivity, equity, and limitations

The scenarios illustrate different distribution priorities: proportional allocation tracks estimated population, while equal allocation treats each NTA as an equal recipient. Neither measures site suitability, parcel capacity, infrastructure, affordability, displacement, or actual housing need. The supplied proportional allocations are fractional, so an implementation would also need a whole-unit rounding rule. These are explicitly **illustrative scenarios**, not forecasts or zoning-capacity estimates.

**Neighborhood comparison table:** [Download the CSV](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Urban_Planning/Question_02/Automated%20No-Policy%20Specilized%20Agent/20261113T203506Z_7f225fdb/artifacts/workspace/bronx_allocation_comparison.csv)
