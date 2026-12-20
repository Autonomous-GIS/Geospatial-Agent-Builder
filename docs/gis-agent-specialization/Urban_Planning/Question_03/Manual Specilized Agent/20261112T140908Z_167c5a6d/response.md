## Preliminary Bronx neighborhood allocation comparison

**Jurisdiction:** Bronx, New York City; the supplied neighborhood geography is NTA 2020.  
**Effective policy date:** Not provided. No claim is made about current or legally effective policy.  
**Decision stage:** Pre-decisional, hypothetical scenario comparison.  
**Objective:** Compare how two supplied housing allocations distribute units among neighborhoods, using the supplied demographic estimates and school-site records as context—not to determine actual development capacity.

### What the supplied data supports

The two allocation layers each contain **50 neighborhood polygons** in **EPSG:4326**, with fields for hypothetical new units, estimated residents, older-adult share, and school-record count. Their geometries and `nta2020` keys passed the available validation checks. The neighborhood boundary layer also has 50 polygons and matching extent.

The school file contains **484 point records**, also in EPSG:4326. The demographic and school data have no documented source URL, custodian, license, or valid date/vintage. The older-adult-share field is missing for **9 neighborhoods** in each allocation layer. These gaps limit how confidently the estimates can be interpreted or compared.

### Scenario comparison

The filenames suggest two different allocation rules:

| Scenario | What the apparent rule emphasizes | Main tradeoff |
|---|---|---|
| **Equal-NTA allocation** (`bronx_housing_equal_nta_allocated.gpkg`) | Spreading units across neighborhood areas on an equal-NTA basis | Treats neighborhoods similarly as units of geography, but does not by itself account for differences in population or housing need. |
| **Population allocation** (`bronx_housing_population_allocated.gpkg`) | Distributing units in relation to estimated residents | Uses population as a demand proxy, but population alone does not establish housing need, feasibility, or equitable outcomes. |

These are **rule-level interpretations from the filenames**, not a verified comparison of neighborhood-level unit counts. The available inspection did not expose the allocation table’s values or confirm the exact formula, totals, or whether both scenarios allocate the same total. I therefore cannot identify which neighborhoods receive more units, quantify differences, or rank neighborhoods from the supplied results here.

### Demographic and school context

The allocation layers include estimated residents and older-adult shares, and the school-site file provides point locations. Those fields could support a contextual review once their values, source vintages, and calculation methods are confirmed. At present, they do **not** establish neighborhood housing need or school capacity: the supplied school records have no documented date or information on enrollment, seats, condition, or service area. A school-record count should not be interpreted as available school capacity or student access.

### Allocation is not developable capacity

These layers show **hypothetical neighborhood allocations**, not parcel-level capacity. No parcel, zoning, or constraint layer was among the discovered files. Accordingly, this comparison does not establish that the allocated units can be built, that zoning permits them, or that any site is suitable. A capacity analysis would require verified parcel and policy inputs, explicit scenario assumptions, and review of physical and legal constraints. Even then, modeled capacity would not be an entitlement, permit, feasibility finding, or property valuation.

### Review needed before using this for a decision

Before drawing neighborhood-level conclusions, confirm the two scenarios’ allocation formulas and totals; obtain demographic and school-data source/vintage documentation; review the missing demographic values; and have the relevant municipal staff verify current policy, zoning, parcel conditions, and school-capacity information. Local draft previews were generated, but they have not been visually reviewed and should not be treated as validated public-engagement maps.
