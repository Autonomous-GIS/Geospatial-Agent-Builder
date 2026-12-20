## Deliverables

- [county_shape_sensitivity.csv](sandbox:/tmp/gis_run_w50v0ycd/workspace/county_shape_sensitivity.csv) — one row per Florida county, with scores, scenario ranks, and rank ranges.
- [screening.gpkg](sandbox:/tmp/gis_run_w50v0ycd/workspace/screening.gpkg) — layer `fl_county_shape_screen`, containing 67 county features in EPSG:3086.
- [assumptions.md](sandbox:/tmp/gis_run_w50v0ycd/workspace/assumptions.md) — methods, sensitivity results, and interpretation limits.

The primary screen is perimeter relative to area, `P / (4 × √A)`, with higher scores ranked higher. **Monroe, Franklin, Pinellas, and Escambia remain in the top four** across the five perimeter-based scenarios, although Pinellas and Escambia switch places. Nine counties appear in the top ten in every scenario. Projection and geodesic alternatives yield very similar ranks; a substantial 2 km simplification stress test changes one top-ten position and causes larger shifts for some lower-ranked counties.

Interpret these as **geographic shape flags, not estimates of actual service-delivery difficulty**. Shape can reflect coastal outlines or islands, but it does not measure roads, travel times, service locations, population, or demand. The supplied file also lacks boundary vintage and mapping-scale metadata, so the stress tests cannot resolve uncertainty in the source boundary representation.
