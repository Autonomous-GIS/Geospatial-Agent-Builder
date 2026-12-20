import os
W=os.environ['AGENT_WORKSPACE']
note='''# Decision note: Centre County population within 10 km of recorded OPEN hospitals

## Result

**Point estimate: approximately 115,900 residents** (unrounded model output: 115,932.8). A defensible tract-resolution spatial bound is **95,351 to 143,449 residents**. This corresponds to about **73.1%** of the supplied Centre County population estimate of 158,576; the bound is 60.1%–90.5%.

Interpret this as people living within a **10 km straight-line (Euclidean) radius** of at least one facility whose supplied record has `status = OPEN`. It is not a count of people who can reach a hospital in 10 km by road, nor evidence of care availability or use.

## Method

- Joined the 41 Centre County tract geometries in `tracts_pa.gpkg` to `acs_pa.csv` by tract GEOID; the population field is `total_population_est`.
- Used all geocoded `OPEN` records in `hospitals.csv`, without a type filter. Searched beyond Centre County: a facility can influence the county estimate if it lies within 10 km of the county boundary. Four facilities qualify: three located in Centre County and one in Blair County (outside Centre). Their recorded types are two general acute care, one psychiatric, and one rehabilitation.
- Constructed 10,000 m planar buffers in EPSG:32618, dissolved them to avoid double-counting overlapping catchments, and clipped the union to Centre County. For polygon-area allocation, transformed to the equal-area CRS EPSG:5070.
- **Point estimate:** allocated each tract's population uniformly over its polygon area and multiplied by the fraction of tract area covered by the dissolved buffer union; summed across county tracts.
- **Lower bound:** count the entire population of tracts fully within the coverage union, and none in partial tracts. **Upper bound:** count the entire population of every tract touched by the union. These are conservative spatial-allocation bounds given tract totals and geometries—not statistical confidence limits. Twenty-four tracts are fully covered, 12 partially covered, and five untouched.

## Reliability and use

**Reliability: moderate for broad, straight-line screening; low-to-moderate for a precise or operational access claim.** The estimate is reproducible and includes the adjacent-county facility, but the 47,? residents of span between the tract-based bounds (48,098) shows substantial sensitivity to where residents are within partially covered tracts. The point estimate depends on uniform population over tract polygons, which can misrepresent settlement patterns, especially where polygons include uninhabited land or water. No finer population surface, residential-building data, or address-level population was supplied.

The provided ACS CSV does not identify its estimate vintage or provide uncertainty intervals, and the hospital file does not establish a status observation date or coordinate accuracy. Therefore temporal alignment and source freshness cannot be assessed. The model also ignores roads, terrain, travel mode, hospital capacity, service eligibility, and actual hospital operations. Some records classified OPEN are not general acute care; they were retained because the requested rule was status OPEN. Do not interpret the result as actual service coverage, current access, or a validated population count. For planning, use the range and treat ~116,000 as a screening estimate; improve it with dated/current population grids or residential locations and a mode-appropriate network travel-time analysis.

## Deliverables

- `population_reach.csv`: one-row summary with point estimate, tract-based bounds, shares, facility/tract counts, and method fields.
- `coverage.gpkg`: EPSG:5070 layers `centre_tracts` (tract estimates, fractions and bounds), `coverage_union` (dissolved union clipped to the county), `facility_buffers_10km` (individual buffers), `nearby_open_hospitals` (four contributing facilities and outside-county flag), and `county_boundary`.

Basic checks passed: 41 county tracts joined with no missing population values; the point estimate falls between the reported bounds and below the county total; output GeoPackage layers and geometries reopened and validated.
'''
# Fix an awkward numeral placeholder with the exact bound width
note=note.replace('47,? residents of span between the tract-based bounds (48,098)', '48,098 residents between the tract-based bounds')
with open(os.path.join(W,'decision_note.md'),'w') as f:f.write(note)
print('wrote',os.path.getsize(os.path.join(W,'decision_note.md')),'bytes')