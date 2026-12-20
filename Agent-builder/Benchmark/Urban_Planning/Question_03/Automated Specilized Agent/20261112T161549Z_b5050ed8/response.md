# Bronx hypothetical housing allocations

I compared the scenarios across the **50 Bronx 2020 Neighborhood Tabulation Areas (NTAs)**—the neighborhood-level geography used in the supplied files. Both distribute **12,000 hypothetical units**. The population-proportional scenario follows the supplied estimated-resident counts; the equal scenario assigns **240 units to each NTA**. The proportional scenario contains fractional allocations, so those values are not whole-unit site plans.

| NTA | Estimated residents | Older-adult share (%) | School records | Population-proportional units | Equal-per-NTA units | Equal minus proportional |
|---|---:|---:|---:|---:|---:|---:|
| Soundview-Bruckner-Bronx River | 67,869 | 12.42 | 19 | 579.8 | 240 | −339.8 |
| Concourse-Concourse Village | 67,780 | 13.94 | 30 | 579.0 | 240 | −339.0 |
| Mott Haven-Port Morris | 56,600 | 12.75 | 35 | 483.5 | 240 | −243.5 |
| Riverdale-Spuyten Duyvil | 47,430 | 28.77 | 5 | 405.2 | 240 | −165.2 |
| Co-op City | 36,000 | 27.25 | 11 | 307.5 | 240 | −67.5 |
| Bronx Park | 32 | — | 0 | 0.3 | 240 | +239.7 |
| Yankee Stadium-Macombs Dam Park | 0 | — | 1 | 0 | 240 | +240.0 |

*“—” denotes a missing older-adult-share estimate, not zero. School figures are inventory-record counts, not capacity.*

## Neighborhood-level comparison

- **Population-proportional:** The supplied resident estimates sum to **1,404,779**. The allocation works out to about **8.54 units per 1,000 estimated residents** in each NTA with a positive estimate. It therefore assigns more to higher-population areas: for example, about 580 units in Soundview-Bruckner-Bronx River and 579 in Concourse-Concourse Village, versus 240 in each under the equal scenario.
- **Equal per NTA:** This rule equalizes units by geography, not by population. It assigns more than the proportional scenario in **20 NTAs** and less in **30**. The positive and negative differences each total about **3,600.2 units**, representing a sizable redistribution among areas.
- The equal rule assigns **240 units to each of eight NTAs with zero estimated residents**. These include areas named North & South Brother Islands, Crotona Park, Hart Island, Woodlawn Cemetery, and Van Cortlandt Park. It also assigns 240 to Bronx Park, with a supplied estimate of 32 residents. The eight zero-estimate areas plus Bronx Park receive **2,160 units** under this rule. This illustrates that equal allocation has no population or developability screen; it does **not** establish that these areas can accommodate housing.
- Older-adult share is descriptive context, but neither rule uses it directly. The proportional scenario is based on total estimated population, while the equal scenario ignores population composition as well as population size. The supplied older-adult shares alone do not establish housing need or site suitability.

## School records and capacity

The school inventory has **484 point records** and **315 distinct `Building_C` codes**. For example, Mott Haven-Port Morris has 35 records and 24 distinct building codes; Concourse-Concourse Village has 30 records and 18 codes. I checked the point records against the supplied NTA counts: all 484 fall within an NTA, and the neighborhood counts match in all 50 NTAs. These records describe locations, not seats, enrollment, condition, or available school capacity, so they cannot show whether schools could serve households associated with either allocation.

## Interpretation and limits

These scenarios are **illustrative distributions, not forecasts, approvals, or measures of actual developable housing capacity**. They allocate units to NTAs but do not identify parcels or sites. The supplied data do not establish zoning permissibility, ownership, physical or environmental constraints, infrastructure availability, or feasible building form. Actual developable capacity cannot be inferred from these allocated totals.

The scenario file describes the proportional basis as area-weighted 2024 ACS estimated population, but the underlying table and weighting procedure were not supplied for independent verification. The older-adult-share vintage and denominator are unspecified, and **nine** such values are missing; they have not been imputed. School inventory vintage and capacity information are also unspecified.

A capacity-based comparison would require parcel-level screening against zoning and site constraints, followed by infrastructure and feasibility assessment. Assessing school impacts would additionally require enrollment and capacity data and assumptions about household and student yield.

The validated, full 50-NTA table—including scenario differences, resident-normalized rates where defined, and school-record/building-code context—is saved as [`bronx_neighborhood_allocation_comparison.csv`](sandbox:/bigdata/s0/abk6234/Agent-Maker/Agent-builder/Benchmark/Urban_Planning/Question_03/Automated%20Specilized%20Agent/20261112T161549Z_b5050ed8/artifacts/workspace/bronx_neighborhood_allocation_comparison.csv).
