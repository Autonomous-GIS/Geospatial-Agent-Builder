## Finding

The reported result is internally inconsistent **if** the exposed-resident estimate and study-area total refer to the same population universe, boundary, and time: exposed residents cannot exceed the total residents in that same area. I could not independently verify the CSV’s numeric values—the available inspection exposed its fields, not the row values—so the size of the discrepancy remains unverified here.

## What the supplied evidence shows

- The draft CSV has fields for the study-area total and estimated exposed residents, but lacks source provenance, issue/valid times, and a recognized status. Validation also flags it as ineligible to treat as a confirmed observed fact.
- The supplied flood-footprint layer has 29 valid polygons, is labeled as a 2021 footprint, and is in EPSG:4326. The supplied population layer has 116 valid multipolygons, is labeled as 2020 population tracts, and includes `P1_001N`; it is in EPSG:4269.
- The population layer’s geographic extent is much broader than the footprint’s extent. That establishes a possible geographic-denominator mismatch, but does **not** prove that the draft used the wrong denominator or that the footprint lies outside the study area.
- The exposure-screening tool refused to calculate because hazard status is missing. Normalizing the footprint as historical also failed because each feature lacks issue and valid times. I will not invent those times or characterize the footprint as current.

## Defensible alternative

I cannot provide a defensible **numeric** alternative exposure estimate from these inputs as currently documented. The appropriate alternative method is an area-weighted screening estimate: intersect the footprint with the population polygons, allocate each tract’s `P1_001N` by the proportion of its area intersected, and compare that result with a total calculated for the **same study boundary and population vintage**. This is a screening estimate, not a count of confirmed affected residents. It should not be “fixed” by simply capping the draft value at the total.

To calculate it, the footprint needs documented status and issue/valid times (or source documentation sufficient to establish these), and the study-area boundary/denominator and its population vintage need to be confirmed. The tool’s rejection means no alternative estimate was completed.

## Demonstrated error vs. possible explanations

**Demonstrated:** the supplied draft result is reported to exceed its supplied total; the draft lacks provenance/status/timing metadata; and the available footprint lacks the status and feature-level times required by the screening workflow.

**Possible, but not established by the evidence:** mismatched study-area boundaries or population vintages, double counting, an incorrect population field or units, or a spatial overlay/allocation error. Human incident command or the data custodian should review the inputs and method before relying on any estimate.
