## Finding

**I can’t defensibly name particular Brooklyn neighborhoods as relatively poorly served from the results exposed by the available GIS tools.** The supplied files contain relevant neighborhood, population, and mapped park-property information, but the computations returned only overall summaries—not the neighborhood-level values needed to rank or identify areas.

What the computations do establish:

- The Brooklyn neighborhood layer has **69 polygons**. Fourteen have no total-population estimate.
- A spatial join of those neighborhoods to the citywide park-property footprints found at least one intersecting footprint in **65 of 69** neighborhoods; **four had none**. The result does not identify which four.
- The neighborhood park-area layer includes fields for park-property area and fraction, but its provenance and date are unverified. A derived area-rate layer was created, but the tool warned that the units and areal consistency need confirmation; the returned summary did not expose neighborhood-level rates.

So the evidence supports a **screening question**, not a neighborhood-level conclusion in this response. Naming areas without the per-neighborhood figures would be speculation.

## What “served” means here

The join tests **polygon intersection**, not distance from residents to a park. It does not measure how many residents are near a property, how far they must travel, or whether a property is usable. Even an area-coverage fraction would describe mapped property inside a neighborhood boundary—not the distribution of that property within the neighborhood or access from homes.

Mapped park property also does **not** demonstrate public access. These data do not establish entrances, opening hours, public-use rights, closures, amenities, accessibility, or whether a mapped parcel functions as a park. A property may be inaccessible or only partly usable; conversely, people may use a park across a neighborhood boundary.

## Strength and limits of the evidence

The supplied layers are spatially usable in basic QA terms: all three passed the available validity checks, with no invalid or missing geometries reported. But the checks also flagged unverified provenance, licensing, date, and positional accuracy. Population fields are incomplete, and the layers’ temporal alignment is not established.

The four non-intersections are therefore a useful **lead for follow-up**, not proof of poor service. Boundary touches, mapping differences, missing population estimates, neighborhood aggregation (the **modifiable areal unit problem**), and differences between residential patterns and area-wide totals can all affect interpretation. No statistical test here establishes a significant disparity, and any ranking across many neighborhoods would warrant attention to multiple comparisons.

## Outputs and next step

The spatial-intersection result is derived layer **D0004** (`join_98f0ddef.gpkg`); the calculated park-area rate is **D0005** (`rate_e5b3eff7.gpkg`). The generated rate should be treated as provisional until its units and area definitions are verified.

To identify neighborhoods defensibly, report a Brooklyn-only table with neighborhood name, park-property area and fraction, population completeness, and a clearly defined population-normalized measure; then check edge cases and map the results. To make claims about *access*, add suitable entrance/access and usable-facility evidence, and use a stated distance model. These results should be reviewed by a human before consequential decisions.
