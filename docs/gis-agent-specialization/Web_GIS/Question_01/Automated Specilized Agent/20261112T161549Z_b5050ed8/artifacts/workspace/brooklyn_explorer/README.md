# Brooklyn Parks & Public Schools Explorer

A static, locally served web map built from the three supplied GeoPackages. All feature data and the map renderer run locally in the browser; no CDN, external map tiles, or API key is used.

## Run

From this folder, run:

```sh
python3 -m http.server 8000
```

Then open <http://localhost:8000/>. A local HTTP server is needed because browsers restrict `fetch()` from `file://`. Stop with Ctrl+C. Python 3 only; no install/build step.

## What is shown

- **628 NYC Parks property-footprint records** selected from `park_property_footprints_nyc.gpkg` where `borough = B` (Brooklyn). Search/filter by recorded name, category, address, ZIP, etc. The map uses property polygons; the inventory does not certify public access, amenities, or current operating status. A feature is a property record, not necessarily a uniquely named destination: names can repeat.
- **600 public-school location records** from `schools_brooklyn.gpkg`, with school name, ATS/building/location identifiers, geographic district, and coordinates. These are location records, not enrollment or student-population data; grades and operating status are not provided. Public-school designation is inherited from the supplied file description; no type/status field independently verifies it.
- **69 Brooklyn neighborhood outlines** from `nta_brooklyn.gpkg`, for geographic context only.

The supplied GeoPackages do not establish a verified common dataset observation/as-of date or authoritative source URLs. The parks and neighborhood files contain uniform row-level `:created_at`/`:updated_at` timestamps (parks: 2026-10-16 13:05:07.827 UTC; neighborhoods: 2026-11-02 19:20:20.395 UTC); these are retained only as source-row metadata evidence and are not asserted as observation dates. The school file has no date field. Park acquisition dates are an attribute and are displayed as recorded. See `metadata.json` for input filenames, selected attributes, record counts, CRS, and validation notes. Exported GeoJSON keeps feature coordinates in the supplied EPSG:4326; the SVG map transforms them to spherical Web Mercator (EPSG:3857) for display. No distance or area measurements are performed. Park acreage is the supplied attribute, not recalculated from the geometry. A blank address or unrecorded property field is missing, not evidence of absence.

The renderer is a simple local vector canvas with neighborhood boundaries, not a street basemap. Geographic outlines and locations can be explored offline; no browser-side geocoding or routing is included.
