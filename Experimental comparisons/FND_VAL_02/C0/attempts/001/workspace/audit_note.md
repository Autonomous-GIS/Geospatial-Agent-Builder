# King County road-boundary audit

## Result

Compared **66,653** road records whose source `county_geoid` is `53033` (King County) with the supplied county polygons. By road-line length, **65,844 (98.79%)** have at least 99% of their mapped length inside the King County polygon. **294** have some, but less than 99%, inside; **515** have no positive-length intersection with King County. In total, the selected lines measure **24,385.9 km**; **24,109.6 km** intersects King and **276.3 km** lies outside it by this measure. Of the 515 records with no King overlap, 470 intersect another Washington county polygon by more than 1 m; the remaining 45 have no >1 m line intersection with any supplied Washington county polygon. The largest-overlap county is not King for 524 records: Kittitas (355), Pierce (109), Snohomish (44), or Chelan (16).

This is a geometry-to-boundary consistency check, not a determination that the source county attribution is legally or administratively wrong. The largest observed overlaps with another supplied Washington county polygon appear in the CSV; boundary-adjacent roads, positional differences, generalized/shoreline polygon edges, and data vintage differences can all produce apparent discrepancies.

## Method

- Read `roads_wa.gpkg`, layer `roads` (EPSG:4326), and retained every record with `county_geoid=53033`; no source rows were removed or edited.
- Read `counties.geojson`, selecting the 39 Washington counties (`STATEFP=53`) and the polygon with `GEOID=53033` (King). Projected the road lines and polygons to **EPSG:32610 (WGS 84 / UTM zone 10N)** for length calculations.
- For each source line, measured its full length and its lineal intersection length with King. `king_overlap_pct` is 100 × (King intersection length / full line length). The outside length is full length minus the King intersection length. Point-only touches contribute zero length.
- `mapped_county_geoid` is the county (or tied counties) with greatest positive intersection length among county intersections exceeding 1 m; this 1 m cutoff only excludes negligible touches/slivers for the dominant-county label. `county_overlap_detail_m` and `other_county_overlap_detail_m` list intersected county GEOIDs and lengths over 1 m. Lengths can be double-counted across polygons where a road follows a shared boundary.
- `audit_class` uses a transparent 99% threshold: `aligned_>=99%`, `partial_overlap` (some King overlap, less than 99%), and `no_King_overlap`.

## Deliverables and retention

`road_boundary_audit.csv` contains all **66,653** King-associated source records, all original attribute columns (`LINEARID`, `FULLNAME`, `RTTYP`, `MTFCC`, `state_code`, `county_geoid`), the source GeoPackage feature ID, and the original line geometry as WKT, followed by the audit fields. Input files were left unchanged.

## Limitations

The result depends on the supplied boundary and road data and their relative positional accuracy. The CSV flags geometric disagreement; it does not resolve its cause, validate road names/identifiers, or infer a road's jurisdiction from address or ownership information. Shared-border intersections may be counted in both counties, so county overlap details are not an exclusive partition of road length.
