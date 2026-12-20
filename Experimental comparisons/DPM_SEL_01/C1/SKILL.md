---
name: tabular-to-spatial
description: Convert tabular data into correct, validated spatial datasets using Python. Use for coordinate columns, WKT/WKB or GeoJSON geometry, address geocoding, and attribute-based spatial reference lookups.
---

# Tabular-to-Spatial Data Conversion

## Purpose

Help a Python-based GIS agent turn records in CSV, Excel, database tables, or other tabular sources into spatial data with explicit, defensible geometry and coordinate reference information.

A successful conversion preserves the source records and attributes, creates the intended geometry, assigns the correct coordinate reference system (CRS), and verifies the output. Never infer an unknown CRS or coordinate order without evidence.

## Core concepts

- **Geometry** describes spatial features: points, lines, polygons, or multi-part variants.
- **CRS** defines how coordinates relate to locations on Earth. A CRS may be identified by an authority code such as `EPSG:4326`, or by a full WKT definition.
- **Assigning a CRS** labels coordinates that are already in that CRS. It does not change coordinate values.
- **Reprojecting** transforms coordinates from one known CRS to another.
- **Geometry source** may be:
  - Coordinate columns such as longitude/latitude or easting/northing.
  - WKT, WKB, or GeoJSON geometry.
  - Addresses or place names requiring geocoding.
  - An identifier that can be joined to an existing spatial reference dataset.
- A **GeoDataFrame** is a pandas DataFrame with an active geometry column and CRS metadata.

Typical tools:

```python
import pandas as pd
import geopandas as gpd
from shapely import wkt, wkb
```

Install dependencies as needed, for example: `pandas`, `geopandas`, and `shapely`. GeoPandas may use `pyogrio` or Fiona for file I/O.

## Required decisions before conversion

Establish the following from source metadata, documentation, or the user:

1. Which columns or values provide location?
2. What do the coordinates represent, and in what order?
3. What is the source CRS?
4. What geometry type is intended?
5. What are the units and expected geographic extent?
6. Should records with missing or invalid location be excluded, retained separately, or treated as errors?
7. What output format and target CRS are required?

If any of these materially affect correctness and cannot be established, ask for clarification or clearly label a provisional result. Do not silently guess a CRS, swap axes, or geocode ambiguous locations.

## Recommended workflow

1. **Inspect the table.** Read it with appropriate encoding, delimiter, sheet, and data types. Review column names, sample values, row count, missing values, and candidate identifiers.
2. **Choose the geometry construction method.** Use coordinate columns when reliable coordinates exist; parse geometry text when geometry is already encoded; geocode only when addresses or place names are the available location source; join to a spatial reference layer when stable keys exist.
3. **Validate inputs before constructing geometry.** Check nulls, data types, ranges, duplicates, and expected extents.
4. **Create geometry and set the source CRS.** Set the CRS only when its identity is known.
5. **Reproject only when needed.** Transform to a suitable CRS for the task or delivery requirements.
6. **Validate results.** Check feature counts, geometry types, CRS, extents, invalid/empty geometries, and representative records.
7. **Write and verify the output.** Prefer GeoPackage for general vector delivery; use another format only when required. Reopen the saved file and repeat key checks.

## Method 1: Create points from coordinate columns

Use this method when each row contains a coordinate pair. Confirm which column is x and which is y. For geographic coordinates, the common order is longitude (x), latitude (y), not latitude then longitude. For projected coordinates, x and y are commonly easting and northing, but verify this from metadata.

```python
import pandas as pd
import geopandas as gpd

df = pd.read_csv("input.csv")

x_col = "longitude"
y_col = "latitude"
source_crs = "EPSG:4326"  # Use only if confirmed by source metadata.

for col in (x_col, y_col):
    df[col] = pd.to_numeric(df[col], errors="coerce")

missing_xy = df[x_col].isna() | df[y_col].isna()
valid = df.loc[~missing_xy].copy()

# These bounds are appropriate only for longitude/latitude in degrees.
out_of_range = (
    ~valid[x_col].between(-180, 180)
    | ~valid[y_col].between(-90, 90)
)
if out_of_range.any():
    raise ValueError(f"{out_of_range.sum()} coordinate pairs are outside longitude/latitude ranges")

gdf = gpd.GeoDataFrame(
    valid,
    geometry=gpd.points_from_xy(valid[x_col], valid[y_col]),
    crs=source_crs,
)
```

For projected coordinates, do not apply longitude/latitude bounds. Check units, plausible coordinate magnitudes, and geographic extent against the documented CRS instead.

### Coordinate checks

- Confirm that both coordinate columns are numeric and use the same CRS and units.
- Count null, non-finite, and implausible values before excluding or repairing records.
- Compare sample points and total extent with known locations or a trusted basemap/reference layer.
- Check for accidental axis reversal. For example, swapped longitude and latitude can still yield numerically valid values but place features far from the intended area.
- Check for sentinel values such as `0`, `-9999`, or repeated default coordinates. Do not treat them as valid locations without evidence.
- Preserve original coordinate columns unless explicitly asked to remove them.

## Method 2: Parse WKT or WKB geometry

Use this method when the table already stores geometry as WKT or WKB. Confirm the encoding and geometry CRS; geometry text alone generally does not establish a CRS.

### WKT

```python
import geopandas as gpd
from shapely import wkt

df["geometry"] = df["wkt_column"].map(
    lambda value: wkt.loads(value) if pd.notna(value) else None
)

gdf = gpd.GeoDataFrame(
    df,
    geometry="geometry",
    crs="EPSG:4326",  # Replace only with the confirmed source CRS.
)
```

Malformed WKT raises an exception. For production work, parse row by row or with a guarded parser so failures can be reported with record identifiers rather than silently discarded.

### WKB

WKB may be stored as bytes, hexadecimal text, or database-specific binary values. Decode according to the actual storage representation:

```python
from shapely import wkb

def parse_wkb(value):
    if pd.isna(value):
        return None
    if isinstance(value, str):
        return wkb.loads(value, hex=True)
    return wkb.loads(value)

df["geometry"] = df["wkb_column"].map(parse_wkb)
gdf = gpd.GeoDataFrame(df, geometry="geometry", crs=source_crs)
```

Do not assume that WKB includes CRS metadata. Confirm CRS separately.

### GeoJSON geometry

For a column containing individual GeoJSON geometry objects, use Shapely’s GeoJSON parser where available, or parse the JSON and construct geometry from the object. Distinguish a geometry object from a complete Feature or FeatureCollection; they are not interchangeable. Confirm whether coordinates follow GeoJSON’s longitude/latitude convention and identify the source CRS from the data specification.

## Method 3: Geocode addresses or place names

Use geocoding when no usable coordinates or spatial key are available. Geocoding returns locations based on a provider’s reference data; results can be ambiguous, incomplete, outdated, or approximate.

Implementation guidance:

- Confirm that geocoding is permitted, especially for personal or sensitive addresses.
- Select a provider appropriate to the region, licensing, privacy, and accuracy requirements.
- Check provider terms, rate limits, attribution rules, and whether results may be stored or redistributed.
- Use a stable record identifier and retain the original address.
- Record the provider, query date, returned match type or confidence, and relevant response metadata.
- Inspect ambiguous, partial, and unmatched results. Do not present unmatched records as located.
- Respect service rate limits and use caching or batching only as permitted by the provider.

Geocoding is not a substitute for verified coordinates where high positional accuracy is required. Report that results are geocoded and state relevant limitations.

## Method 4: Join records to an existing spatial reference layer

Use this method when rows contain stable identifiers such as administrative codes, parcel IDs, or facility IDs that match a trusted spatial dataset.

- Normalize key types and formatting without destroying meaningful leading zeros.
- Check key uniqueness on the reference side and document one-to-one, one-to-many, or many-to-one relationships.
- Measure unmatched keys and duplicate matches before accepting the join.
- Preserve the source key and record counts; do not rely on row order.
- Use a spatial dataset whose vintage, coverage, and CRS suit the task.
- Report unmatched or multiply matched records for review.

A key join does not imply that the source table’s attributes describe the same vintage or boundary definition as the reference geometry.

## CRS handling

### Assigning a CRS

Set CRS metadata only when the coordinate values are already expressed in the identified CRS:

```python
gdf = gdf.set_crs("EPSG:4326")
```

Use this when the CRS is known but missing from the in-memory object. Do not use it to convert coordinates.

### Reprojecting

Transform coordinates only after the source CRS is correctly set:

```python
projected = gdf.to_crs("EPSG:26910")  # Example only; choose for the location and task.
```

Choose a projected CRS appropriate to the area and analysis. Projected coordinates are often preferable for distance, area, buffering, and other measurements. Do not assume a particular UTM zone or projected CRS is suitable without considering the feature extent and task.

### Important distinctions

- `set_crs(...)` labels coordinates; `to_crs(...)` transforms coordinates.
- Reprojecting data with an incorrect source CRS produces incorrect results.
- CRS axis-order conventions vary by specification. For GeoPandas point creation, supply x then y and verify the result against known locations.
- A missing CRS must remain explicitly unknown until resolved; do not invent an EPSG code based on coordinate magnitude alone.

## Geometry quality and repair

Check for missing, empty, and invalid geometries:

```python
missing = gdf.geometry.isna()
empty = gdf.geometry.is_empty
invalid = ~gdf.geometry.is_valid

print({
    "rows": len(gdf),
    "missing_geometry": int(missing.sum()),
    "empty_geometry": int(empty.sum()),
    "invalid_geometry": int(invalid.sum()),
    "geometry_types": gdf.geom_type.value_counts(dropna=False).to_dict(),
})
```

Do not automatically repair invalid geometries without reporting the change. If repair is appropriate, preserve the original geometry or document the operation, compare before and after geometry types and counts, and confirm that the result remains suitable for the intended use. Repair methods can change geometry structure or meaning.

## Writing spatial outputs

GeoPackage is a generally robust single-file choice:

```python
gdf.to_file("output.gpkg", layer="features", driver="GPKG")
```

For analysis in Python, GeoParquet may be appropriate when supported by the environment:

```python
gdf.to_parquet("output.parquet", index=False)
```

Use Shapefile only when interoperability requires it; it has limitations including short field names, restricted field types, and multiple companion files. Preserve a stable feature ID where possible, and avoid relying on implicit row indices as identifiers.

When exporting, make output CRS, layer name, encoding, field names, geometry type, and handling of null geometries explicit where the driver supports it. Ensure the destination does not overwrite valuable data unintentionally.

## Verification checklist

After conversion, verify both the in-memory data and the written output.

### Structural checks

- Input row count, accepted feature count, and excluded/error counts are accounted for.
- Expected geometry column is active.
- Geometry types match the requested result (for example, `Point` for coordinate pairs).
- CRS is present and matches the confirmed source or requested target CRS.
- Required attributes and identifiers are preserved.
- No unexpected duplicate, missing, or reordered records have been introduced.

### Spatial checks

- Extent is plausible for the stated region and CRS.
- Coordinates or geometries are not all identical unless expected.
- No unexpected empty or null geometries remain.
- Invalid geometry counts are understood and handled appropriately.
- Sample records agree with known locations, source maps, or a trusted reference.
- For projected outputs, coordinates and units are plausible for the target CRS.

### Round-trip checks

Reopen the saved output and compare core properties:

```python
check = gpd.read_file("output.gpkg", layer="features")

assert len(check) == len(gdf)
assert check.crs == gdf.crs
assert check.geometry.notna().all()
```

For a stricter check, compare stable IDs, geometry types, bounds within an appropriate tolerance, and key attributes. Serialization can alter representation slightly, so compare geometries using an appropriate spatial tolerance rather than requiring identical text formatting.

### Report

Summarize:

- Input source and location fields or geometry encoding.
- Source and output CRS, including how they were established.
- Conversion method and output format.
- Input, output, unmatched, excluded, and invalid record counts.
- Any repairs, reprojections, geocoding, or assumptions.
- Verification performed and known limitations.

## Common errors and remedies

| Error | Likely cause | Remedy |
|---|---|---|
| Features appear in the wrong continent or region | Wrong CRS, swapped axes, or incorrect units | Recheck source metadata, x/y order, units, and known locations; rebuild or reproject correctly |
| Coordinates appear unchanged after CRS conversion | CRS was assigned instead of transformed, or source and target CRS are the same | Confirm the source CRS and use `to_crs()` for transformation |
| `to_crs()` fails or results are implausible | Source CRS is missing or incorrect | Establish the actual source CRS before transformation |
| Longitude/latitude bounds fail | Wrong fields, projected coordinates, bad values, or axis reversal | Verify coordinate definitions; do not apply geographic bounds to projected data |
| WKT parsing fails | Malformed text, non-WKT values, or nulls | Identify bad rows by stable ID, validate encoding, and report parsing failures |
| Output contains fewer rows than input | Null coordinates, parsing failures, filters, or duplicate handling | Reconcile counts and explicitly document each exclusion |
| Geocoder returns a plausible but wrong match | Ambiguous address or insufficient context | Add locality/country context and inspect match confidence and returned address |
| Geometry type changes during repair | Repair altered topology or multipart structure | Review before/after geometries; retain originals and document the operation |
| Output file loses fields or names | Format limitations, especially Shapefile constraints | Prefer GeoPackage or GeoParquet; inspect exported schema |
| Join creates duplicate or missing features | Key formatting mismatch or non-unique reference keys | Normalize keys carefully and assess join cardinality before merging |

## Operating principles

- Preserve raw source values and create derived fields rather than overwriting evidence.
- Make assumptions explicit and distinguish confirmed metadata from inference.
- Prefer deterministic, reproducible transformations with logged parameters.
- Never silently discard records, swap coordinates, guess a CRS, or claim precision unsupported by the source.
- Match the method and output CRS to the intended use, not merely to software defaults.
- Treat a successful file write as insufficient proof: validate content, spatial plausibility, and round-trip integrity.