## Assessment

**The supplied files are suitable for exploratory mapping and qualified counts of listed facility records by neighborhood, but are not sufficient on their own to establish service availability, adequacy, or access.** A mapped record does not establish that a service is currently operating, has capacity, or is accessible to neighborhood residents.

## Defensible uses

- Map the **10,030 Brooklyn-labelled facility records** and summarize them by clearly defined facility type or group, after addressing location and assignment exceptions.
- Use the **69 Brooklyn NTA2020 polygons** as a neighborhood framework for screening or descriptive comparisons, while identifying that unit and boundary vintage.
- Compare *listed records* within a single, well-defined service category, with the source and counting rules stated. The inventory spans **25 facility groups, 406 facility types, and 49 data sources**, so an undifferentiated total would be difficult to interpret.

## Geographic coverage and assignment problems

I compared the CSV’s latitude/longitude points with the GeoPackage polygons. The polygons are explicitly **EPSG:4326**; the CSV does not explicitly declare a CRS, so this check assumes its latitude/longitude fields use the same geographic coordinate system.

- **148 records have coordinates of (0,0)** and cannot be located in Brooklyn.
- **47 other records have valid-looking coordinates but fall outside all supplied Brooklyn NTA polygons.** Several appear to be waterfront-related. Of these, 38 have no `nta2020` value; the others have an assigned value despite falling outside the polygons.
- **186 records lack `nta2020`**—the 148 with zero coordinates plus 38 others.
- **Three records labelled Parade Grounds are inconsistent:** their CSV code is `BK0902`, but their coordinates fall in `BK5591` (Prospect Park).
- **67 of the 69 polygons contain at least one facility point.** The two with none are Holy Cross Cemetery and Jamaica Bay (West); those zero counts should not be read as evidence of unmet service need without considering population and land use.
- The CSV includes codes from outside Brooklyn—`MN0101`, `MN0191`, `MN0303`, and `QN1003`—which should be reviewed before neighborhood summaries.

These are spatial consistency checks, not independent validation of the original geocoding or each source’s assignment method.

## Interpretation limits and next steps

The facilities CSV has no observed date/year fields or file-level source/version date, so **currency and current operating status are unknown**. It also does not establish opening hours, eligibility, service capacity, or actual catchments. Capacity is zero in **9,432 records** and its type is missing in **9,371**; zero should not be assumed to mean confirmed zero capacity. The `Local`/`Regional` labels are not catchment boundaries.

Repeated names and coordinate pairs also need care: **2,319 rows have a facility name repeated elsewhere, and 4,275 rows have a coordinate pair repeated elsewhere.** These may reflect co-location or multiple source records, not necessarily duplicate services; do not deduplicate without an entity rule.

For claims about availability or equity, obtain dated source inventories and operational status; resolve or explicitly account for the location/code exceptions; define service-specific counting, deduplication, and capacity rules; and add appropriate population and access measures. The audit record is at `Workspace/skill_task_state.json`.
