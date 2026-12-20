from pathlib import Path
import os
w=Path(os.environ['AGENT_WORKSPACE'])
text='''# Florida county shape screening: assumptions and interpretation

## Purpose and scope

This is a **geographic-shape-only screening exercise** for the 67 Florida counties. Shape is used as a possible flag for geometry that could plausibly complicate service delivery; it is **not a measure or prediction of actual service-delivery difficulty**. No road network, travel time, population, service locations, barriers, ferry/bridge access, demand, or operational data were supplied or modeled. A high screen rank should prompt follow-up, not determine resource allocation or service performance.

## Input and geographic unit

- Input: `counties.geojson` in the read-only input directory; input CRS was EPSG:4326 (longitude/latitude).
- Selected records using `STATEFP = 12`; 67 unique county GEOIDs were retained. `GEOID` is the join key and county names are provided for readability.
- Every source feature was a non-empty, valid Polygon or MultiPolygon. Four Florida records are MultiPolygons; each was retained as **one county feature**, with area and perimeter summed over the geometry and hull/rectangle metrics evaluated for the whole feature. No geometry repair was performed. No interior rings were found in the Florida geometries.
- The file did not provide a documented vintage, scale, boundary lineage, or explicit statement about treatment of land/water in county polygons. Metrics describe the input geometries as provided, including any coastlines/islands and any water boundary representation in that file; they should not be interpreted as a definitive measurement of inhabited land or accessible territory.

## Projection and shape measures

The principal measurement CRS is **EPSG:3086, NAD83 / Florida GDL Albers**, a statewide projected CRS with metre units. Planar area and length were measured after reprojection. The projection comparison reruns the measurements in **EPSG:5070, NAD83 / Conus Albers**. Both are equal-area projections; projected perimeters and shape ratios can still vary with projection. These are planar measurements, not geodesic measures.

Feature-level metrics are:

| Metric | Definition | Rank direction for potential geometric challenge |
|---|---|---|
| Area | Polygon area; square kilometres in outputs | Not ranked: size is not shape and is not included in the screen composite |
| Perimeter | Boundary length; kilometres | Not ranked alone |
| Circularity | `4*pi*area/perimeter^2` | Lower = higher challenge rank |
| Solidity | `area / convex-hull area` | Lower = higher challenge rank |
| Rotated rectangle fill | `area / minimum-rotated-rectangle area` | Lower = higher challenge rank |
| Elongation | Long / short side of minimum rotated rectangle | Higher = higher challenge rank |
| Perimeter convexity | `convex-hull perimeter / perimeter` | Lower = higher challenge rank |
| Bounding-box fill | `area / axis-aligned bounding-box area` | Lower is shown as a diagnostic rank, but excluded from the composite because it is sensitive to map-axis orientation |

Perimeters include all polygon boundary rings; there were no interior rings in this Florida subset. The four multiparts are not exploded, so convexity, fill, and elongation can reflect separation and spread of components, not only the form of a single component. Metrics are sensitive to geometry resolution, boundary detail and generalization; perimeter-based measures in particular should not be treated as scale-independent.

## Ranking and sensitivity design

Within each scenario and metric, counties are ranked by the direction above: **rank 1 means greatest geometric challenge**. Equal values receive average ranks. The five core measures (circularity, solidity, rotated-rectangle fill, elongation, perimeter convexity) are combined by the **unweighted mean of their ordinal ranks**. The resulting mean rank is itself ranked, again with rank 1 most concerning. This is a transparent screening convention, not a validated composite or calibrated difficulty scale. It assumes equal indicator importance and does not eliminate redundancy among indicators.

Four measurement scenarios were compared:

1. `3086_raw`: original geometries measured in EPSG:3086 (primary scenario).
2. `5070_raw`: original geometries measured in EPSG:5070 (projection sensitivity).
3. `3086_simplify_250m`: EPSG:3086 geometries simplified with a 250 m tolerance, preserving topology, then measured.
4. `3086_simplify_1000m`: same with a 1,000 m tolerance.

Simplification is an intentionally coarse boundary-resolution sensitivity test, **not** a claim that these are the true positional uncertainty or scale of the input. It can remove or alter small boundary details. No repairs, clipping, or area threshold were applied.

The sensitivity summary ranks each county using its mean composite rank over the four scenarios. `min_scenario_rank` and `max_scenario_rank` describe the range of its composite rank across those runs; `sd_scenario_rank` is the standard deviation. They quantify ranking sensitivity to these specific choices only, not uncertainty from all possible datasets or modeling decisions.

## Findings and interpretation

The aggregate screening order was highly stable across the tested scenarios: every scenario had Spearman rank correlation of at least **0.9983** against the primary composite ranking, and the same ten counties occupied the top ten in every scenario: **Franklin, Pinellas, Monroe, Lake, Volusia, Escambia, Charlotte, Gulf, Sumter, and Lee**. All ten were top-ten in 4/4 scenario runs. Across county composite ranks, the average within-county scenario standard deviation was about **0.43 rank places** (maximum **1.75**); mean max-minus-min spread was about **0.90 places**. This says the *chosen rank-based composite* is stable under the tested projection and simplification variants.

Stability is not universal at the indicator level. Among the five core metrics, individual county rank Spearman correlations with the primary run fell as low as **0.9952** in the 1,000 m simplification test. A county's rank on an individual indicator can move as much as **9 places** (elongation) in the tested variants, even while the combined top ten stays unchanged. In the primary run, circularity and solidity ranks were strongly correlated (Spearman about **0.91**), while elongation was weakly correlated with the other indicators. Thus, the five-indicator average partly gives extra influence to closely related compactness measures; high composite stability should not be mistaken for independent confirmation by five distinct dimensions.

The top-ranked counties are best interpreted as geometries with relatively challenging combinations of irregularity, low compactness/fill and/or elongation **under this chosen set of proxies**. The ranking does not establish that their residents face longer trips, that county area is hard to serve, or that a particular program should be prioritized. A real service-access assessment should add population distribution, network-based travel times, water crossings/islands, facility locations and service demand, and should validate the proxy against observed operational outcomes. Consider reviewing individual metric columns and maps, especially for multipart/coastal counties, rather than relying on a single composite rank. There is no universal cutoff for “difficult.”

## Deliverables

- `county_shape_sensitivity.csv`: tidy county × scenario × metric table. Includes raw values, indicator ranks and directions, per-scenario composite ranks, and cross-scenario rank summaries. `bbox_fill` is included as a diagnostic but is not part of the five-metric composite. In `rank_percentile`, 1 is the highest challenge rank and 0 is the lowest.
- `screening.gpkg`: Florida county geometries in EPSG:3086, one feature per county, with primary-scenario metric values/ranks and cross-scenario rank summaries. Layer: `county_screening`. Area/perimeter fields are `area_km2` and `perimeter_km`.
- `assumptions.md`: definitions, choices, findings and limitations.

## Reproducibility / checks

The source Florida geometries were valid and non-empty. All four scenario sets remained valid and non-empty after projection/simplification, with the same 67 feature records and no geometry repair. Metric invariants were checked: circularity, solidity, rectangle fill and bounding-box fill fall in (0, 1] (within numerical tolerance); elongation is at least 1. Shape values are planar and in the units noted above. Implemented with GeoPandas, Shapely and SciPy (versions 1.2.0, 2.2.0 and the local SciPy environment respectively); ranks use average ties. The input does not include an explicit stable vintage/scale citation, so exact reproduction from another boundary release is not guaranteed.
'''
(w/'assumptions.md').write_text(text)
print('markdown written', (w/'assumptions.md').stat().st_size)
