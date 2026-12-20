## Assessment

**The files are a useful starting inventory, but they are not sufficient as supplied for defensible neighborhood-level service-availability conclusions.** They could support exploratory counts of recorded facilities after location and boundary checks. They do not establish that the records are current, complete, accurately located, or comparable measures of services available to residents.

## What the data support

- The facilities CSV contains **10,030 records**. `uid` is complete and unique across all rows, making it a usable record identifier.
- Facility records include service-category fields (`facgroup`, `facsubgrp`, `factype`), capacity fields, and both `nta2010` and `nta2020` assignments. These are useful for exploratory inventory summaries, subject to checking their definitions and completeness.
- The boundary file contains **69 neighborhood polygons**, with unique, non-null `nta2020` values. Its CRS is **EPSG:4326 (WGS 84)**. Polygon geometry checks found no missing, empty, invalid, or duplicate geometries.
- The facilities’ `nta2020` field provides a possible route to summarizing records by neighborhood, but its correspondence to the boundary keys has not been verified.

## Geographic coverage and quality concerns

- The facilities file is a **CSV table**, not a recognized spatial layer: its `geometry` field is text-like, has **148 nulls**, and has no reported geometry type or CRS. The facilities therefore have not had point geometry or point-in-polygon location QA.
- Although latitude and longitude have no reported nulls, their ranges include **0** (`latitude`: 0–40.7392; `longitude`: −74.0407–0). Zero coordinates are not plausible Brooklyn locations and indicate at least some bad or placeholder locations. The tools did not report how many records are affected. The coordinate values also have no declared CRS, so their apparent longitude/latitude form should be verified rather than treated as confirmed metadata.
- There are **186 nulls** in `nta2020` (and also in `nta2010`, census-tract fields, and `schooldist`). These records cannot be assigned to neighborhoods using the supplied neighborhood code without another verified location or crosswalk.
- The facilities’ `nta2020` field has **71 distinct non-null values**, compared with **69** unique `nta2020` values in the boundary file. This mismatch needs reconciliation before treating code-based neighborhood totals as complete or consistent. No spatial join was performed to test the codes against the polygons.
- The boundary topology audit found **two overlapping polygon pairs** (IDs `26`/`65` and `37`/`42`). Geometry QA passed, but the overlaps should be investigated before interpreting boundary-based totals or areas; their practical effect is not quantified here.
- The facility coordinate extent includes zero values and a maximum latitude slightly north of the boundary layer’s maximum latitude. These extent comparisons flag locations to review, but do not establish which records fall outside the actual neighborhood polygons.

## Limits on interpretation

The files have no declared custodian, license, or facility valid-time/date. Thus, ownership, reuse rights, and whether facilities are open or current are unknown. The neighborhoods are labeled with `nta2020`, but that alone does not establish temporal alignment with the facilities.

`capacity` is populated, but `captype` is missing for **9,371 records**. Capacity values therefore should not be summed or compared as a common measure without understanding their units and meanings. The data also do not establish operating hours, service eligibility, actual service volume, catchment areas, travel access, or population need. Facility counts would describe the records in this inventory—not by themselves whether residents can obtain a service or whether supply is adequate.

The CSV contains address fields flagged for steward review. Assess privacy and handling requirements before distributing record-level outputs.

## Recommendation

Use the files for **preliminary inventory and data-quality work**, not an unqualified neighborhood availability ranking. Before analysis, verify source provenance and dates; validate facility coordinates and their CRS; investigate the 148 missing geometry values, zero-coordinate records, and 186 missing neighborhood assignments; reconcile the 71 facility codes against the 69 polygon codes; and review the two polygon overlaps. Define service categories and capacity units, and bring in current operating status and a suitable population or access measure if the intended conclusion concerns availability to residents.

**Source checksums:** facilities CSV `ce89c5a92b681f45f28f2aa729c10521f14d3b39a80d68ef31f63a668e28e907`; neighborhood GeoPackage `91eab2802f891cb234e045be1a2118bc380552d207931a4392faf8a89324fb66`. No source files were modified and no derived analysis output was created.
