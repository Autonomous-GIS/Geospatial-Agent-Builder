Completed and validated all three deliverables:

- [county_shape_sensitivity.csv](sandbox:/tmp/gis_run_e0n3ssv6/workspace/county_shape_sensitivity.csv) — 67 Florida counties, shape scores, component ranks, consensus rank, and sensitivity diagnostics.
- [screening.gpkg](sandbox:/tmp/gis_run_e0n3ssv6/workspace/screening.gpkg) — `florida_counties` layer with valid county geometries and screening attributes in EPSG:3086.
- [assumptions.md](sandbox:/tmp/gis_run_e0n3ssv6/workspace/assumptions.md) — metric definitions, assumptions, limitations, and stability interpretation.

The rankings depend substantially on which shape feature is measured: pairwise rank correlations range from −0.31 to 0.91. Perimeter compactness rankings were much more stable under the tested geometry simplifications. The consensus puts Monroe first, but its component-rank range is wide, so that position should be treated as metric-dependent—not as evidence that service delivery is difficult there.