# Road-Length Measurement in Python GIS

## Purpose

Use this skill to calculate, summarize, and validate road lengths from vector GIS data. It covers measurements per feature, per road class or area, and for clipped study areas. It also distinguishes geometric road length from network distance, unique physical centerline length, and lane length.

The core rule is: **define what counts as a road and what “length” means before calculating it.** A technically correct geometry measurement can still answer the wrong question if the data contain duplicate records, separate carriageways, or roads outside the intended area.

## 1. Define the measurement

Before processing, record:

- **Input features:** road centerlines, road edges, route records, or another representation.
- **Population:** which road classes, statuses, and access types are included.
- **Measure:** feature length, unique mapped linework, network distance, or lane-length.
- **Geographic scope:** the full dataset, an administrative area, a study-area polygon, or another boundary.
- **Units and precision:** usually metres and kilometres; avoid reporting more precision than the data support.
- **Dimensionality:** standard line length is 2D and ignores elevation (Z).
- **Data date and source:** roads and boundaries may represent different vintages.

Common measures:

| Measure | Meaning | Important consideration |
|---|---|---|
| Sum of feature lengths | Adds the length of every included record | Overlapping or duplicate records are counted repeatedly |
| Unique mapped linework length | Length of the union of line geometries | Can collapse coincident lines that represent separate roads |
| Length within an area | Length of road geometry inside a polygon | Requires clipping or an equivalent overlay |
| Network distance | Distance along a connected route through the road graph | Not the same as geometry length; requires routing/network analysis |
| Lane-kilometres | Road length weighted by lane count | Requires reliable lane-count attributes and an explicit treatment of missing values |

Unless specified otherwise, interpret a road-length request as **the sum of 2D centerline lengths of eligible road features**, with each eligible source feature counted once and no automatic deduplication.

## 2. Choose the measurement method

### Projected planar measurement — preferred for local and regional work

Use a suitable projected CRS whose units are known and whose distortion is acceptable for the study area. Calculate geometry length in that CRS, then convert its units to metres.

This is generally the preferred approach for a city, county, or region when an appropriate local projection is available.

### Geodesic measurement — useful when no suitable local projection covers the study area

Calculate ellipsoidal distances after transforming the line geometries to longitude/latitude. Geodesic measurement is often useful for very large extents or data spanning multiple projection zones.

It does not resolve source-data errors, duplicates, or the meaning of a road feature. Choose the ellipsoid deliberately; WGS84 is a common default.

### Do not measure in longitude/latitude using planar length

A geometry stored in a geographic CRS has coordinates in angular units, usually degrees. Its planar `.length` is in degrees, not metres. Do not convert that result to kilometres using a fixed degrees-to-distance multiplier.

### Projection selection guidance

- For a compact area, use an authoritative local projected CRS suitable for distance measurement.
- UTM can be reasonable for areas within a suitable zone, but is not automatically appropriate for broad, multi-zone, polar, or unusually shaped regions.
- For broad extents, consider a regional projection with acceptable distance distortion or use geodesic lengths.
- Do not choose a CRS solely because it is commonly used for mapping or area measurement.
- Confirm the CRS from reliable metadata. Do not assign a CRS merely to make an operation run.

## 3. Recommended workflow

1. **Inspect the data.** Check CRS, geometry types, null and empty geometries, feature count, important attributes, and likely duplicates.
2. **Define inclusion rules.** Filter by road class, operational status, access, and other criteria before summing.
3. **Select a measurement method.** Choose a suitable projected CRS or an ellipsoidal method.
4. **Measure each feature.** Retain a per-feature result so the summary can be traced and audited.
5. **Apply spatial scope.** If measuring inside an area, clip the road geometries to that area before measuring.
6. **Aggregate.** Sum the per-feature values using the requested grouping and state whether overlapping records were counted.
7. **Validate.** Check units, geometries, totals, spatial scope, duplicates, and plausibility.
8. **Report method and assumptions.** Include CRS or ellipsoid, filters, clipping method, units, data source/date, and relevant limitations.

## 4. Python implementation

The following helper supports projected planar measurement and WGS84 ellipsoidal measurement. It requires a defined source CRS and accepts only `LineString` and `MultiLineString` geometries. It returns metres per input feature; null or empty geometries receive `NaN`.

```python
import geopandas as gpd
import numpy as np
from pyproj import CRS, Geod

def road_lengths_m(gdf, method="projected", target_crs=None):
    """
    Return a pandas Series of 2D road lengths in metres, one per feature.

    method="projected":
        Reproject to target_crs and measure planar geometry length.
        target_crs must be a suitable projected CRS with linear units.

    method="geodesic":
        Reproject to EPSG:4326 and measure on the WGS84 ellipsoid.
    """
    if gdf.crs is None:
        raise ValueError(
            "Input CRS is missing. Establish the correct CRS from reliable "
            "metadata before measuring."
        )

    if method == "projected":
        if target_crs is None:
            raise ValueError("Provide a suitable projected target_crs.")

        target = CRS.from_user_input(target_crs)
        if not target.is_projected:
            raise ValueError("target_crs must be a projected CRS.")

        if not target.axis_info or target.axis_info[0].unit_conversion_factor is None:
            raise ValueError("Could not determine target CRS linear-unit conversion.")

        # Conversion factor converts one CRS unit to metres.
        unit_to_m = target.axis_info[0].unit_conversion_factor
        measured = gdf.to_crs(target)

        def measure_one(geom):
            if geom is None or geom.is_empty:
                return np.nan
            if geom.geom_type not in {"LineString", "MultiLineString"}:
                raise ValueError(
                    f"Expected line geometry; found {geom.geom_type}."
                )
            return geom.length * unit_to_m

    elif method == "geodesic":
        measured = gdf.to_crs("EPSG:4326")
        geod = Geod(ellps="WGS84")

        def measure_one(geom):
            if geom is None or geom.is_empty:
                return np.nan
            if geom.geom_type not in {"LineString", "MultiLineString"}:
                raise ValueError(
                    f"Expected line geometry; found {geom.geom_type}."
                )
            return abs(geod.geometry_length(geom))

    else:
        raise ValueError("method must be 'projected' or 'geodesic'.")

    return measured.geometry.apply(measure_one).rename("length_m")
```

Example for a local projected CRS:

```python
roads = gpd.read_file("roads.gpkg")

# Choose this CRS based on the location and measurement requirements.
lengths_m = road_lengths_m(
    roads,
    method="projected",
    target_crs="EPSG:26918",
)

roads["length_m"] = lengths_m
roads["length_km"] = roads["length_m"] / 1_000
total_km = roads["length_km"].sum(min_count=1)
```

For geodesic lengths:

```python
roads["length_m"] = road_lengths_m(roads, method="geodesic")
roads["length_km"] = roads["length_m"] / 1_000
```

Do not copy an example EPSG code without checking that it is appropriate for the data’s location.

### Filtering and aggregation

Apply inclusion filters before calculating or summing lengths. Preserve the filter in the analysis record.

```python
eligible = roads.loc[
    roads["status"].eq("open")
    & roads["road_class"].isin(["primary", "secondary", "local"])
].copy()

eligible["length_m"] = road_lengths_m(
    eligible,
    method="projected",
    target_crs="EPSG:26918",
)

by_class_km = (
    eligible.groupby("road_class", dropna=False)["length_m"]
    .sum(min_count=1)
    .div(1_000)
)
```

Consider how missing category values are handled. Excluding them silently can make totals differ from the full eligible network.

### Measuring length inside a polygon

Clip the roads to the area of interest, then measure the clipped geometries. Ensure the boundary and roads use compatible CRSs before clipping. A projected CRS is usually convenient for this operation.

```python
roads = gpd.read_file("roads.gpkg")
area = gpd.read_file("study_area.gpkg")

if roads.crs is None or area.crs is None:
    raise ValueError("Both roads and study area must have known CRSs.")

# Use a suitable projected CRS for the location.
work_crs = "EPSG:26918"
roads_work = roads.to_crs(work_crs)
area_work = area.to_crs(work_crs)

roads_inside = gpd.clip(roads_work, area_work)

roads_inside["length_m"] = road_lengths_m(
    roads_inside,
    method="projected",
    target_crs=work_crs,
)
total_inside_km = roads_inside["length_m"].sum(min_count=1) / 1_000
```

Clipping may split a source road into multiple line parts. That is expected: the sum of the clipped parts measures the geometry inside the area. Check whether the intended boundary includes roads lying exactly on its edge, since boundary handling and precision can affect those cases.

## 5. Geometry and data handling

### Null, empty, and invalid geometries

- Inspect null and empty geometries and report how many were excluded or returned as missing.
- Line-measurement workflows should not silently convert polygons or points into line measurements.
- A non-empty line may still be malformed or have unexpected coordinate values. Validate geometries and inspect suspicious records.
- Do not automatically repair geometries without checking what the repair does. Repair operations can change geometry types or split features.

### Multipart and split features

A `MultiLineString` can be measured as one feature; its length is the sum of its line parts. Roads split at intersections or source-data boundaries may produce many features. Summing their lengths is valid when the parts represent distinct portions of the network.

### Duplicates and overlaps

Do **not** automatically remove coincident lines. Coincident geometries can indicate:

- duplicate records,
- a road represented in two data sources,
- separate carriageways,
- a bridge and a road beneath it,
- multiple logical routes sharing pavement,
- repeated or overlapping network records.

First determine the intended measure. If duplicates are known data errors, identify them using source IDs, provenance, attributes, and spatial inspection. Geometry-only deduplication can remove real roads.

A geometric union can be used to estimate unique 2D linework, but it can collapse coincident features and ignore distinctions such as grade separation. It is not a default cleaning step.

### Z values and grade separation

Standard Shapely and GeoPandas length calculations are ordinarily 2D: elevation does not contribute to length. A bridge crossing another road does not become a junction merely because their 2D lines intersect. Use a 3D method only when the data and requested definition specifically require 3D distance.

### Lane-kilometres

For lane-kilometres, calculate a stated road length and multiply by a reliable lane count:

```python
roads["lane_km"] = (
    roads["length_m"]
    * roads["lane_count"]
    / 1_000
)
```

This assumes `lane_count` describes the intended feature or carriageway. Define how to handle missing, zero, implausible, or directional lane counts. Do not infer lane count from line duplication without validating the source model.

## 6. Common errors and their remedies

| Error | Why it matters | Remedy |
|---|---|---|
| Measuring in a geographic CRS with `.length` | The result is angular, not a ground distance in metres | Reproject to a suitable projected CRS or use geodesic measurement |
| Missing or incorrectly assigned CRS | Reprojection and distance calculations become unreliable | Establish the true CRS from authoritative metadata; distinguish setting from transforming a CRS |
| Using a projection unsuitable for the area | Projection distortion can bias lengths | Select a projection suitable for distance in the study area, or use geodesics |
| Summing all records without checking overlap | Duplicate or coincident records inflate totals | Define whether the result is record length or unique physical linework; inspect overlaps |
| Removing coincident geometries automatically | Can erase separate carriageways or stacked roads | Deduplicate only when the data model confirms records are duplicates |
| Measuring roads that cross a boundary without clipping | Counts the full crossing feature, not just the portion inside | Clip to the study-area polygon before measuring |
| Treating clipped fragments as new roads | Can distort counts, though their lengths can still sum correctly | Preserve source IDs through clipping and aggregate fragments back to source features when needed |
| Treating feature count as road count | Features may be segmented, multipart, or duplicate records | Report length separately from feature or route counts |
| Reporting excessive decimal places | Suggests more precision than the source supports | Round according to source accuracy and scale |
| Ignoring nulls or missing categories | Can yield incomplete or misleading group totals | Report exclusions and include or separately summarize unknown values |
| Assuming geometry length is route distance | Direct line length does not calculate a path through a network | Use routing/network analysis for origin-to-destination travel distance |

## 7. Verification and quality control

A trustworthy result should be reproducible and traceable. Apply checks appropriate to the data and requested measure:

### CRS and units

- Confirm the input CRS is present and correct.
- Confirm the target CRS is projected for planar measurement.
- Confirm the output unit conversion; for example, metres to kilometres is division by 1,000.
- If geodesic measurement is used, record the ellipsoid and the geographic coordinate transformation used.

### Feature-level results

- Inspect minimum, maximum, median, and total feature lengths.
- Review zero, missing, and unusually long feature lengths.
- Map the longest features and sampled short features.
- Check that the stored `length_m` field matches a fresh calculation.

### Population and scope

- Record source and output feature counts.
- Record filters, excluded records, and missing attribute values.
- For clipped results, confirm that the study-area CRS and geometry are correct and that output geometries are inside the intended area.
- Preserve source identifiers through clipping or overlays when possible.

### Duplication and overlap

- Compare totals before and after known duplicate filtering, but do not assume a lower total is more correct.
- Inspect coincident or heavily overlapping lines in a map and compare their IDs and attributes.
- Check whether the data represent road centerlines, separate carriageways, route memberships, or road edges.

### Independent checks

- Recalculate a sample of features using another suitable method, such as a different appropriate projection or geodesic calculation. Small differences can be expected because of projection distortion and numerical details.
- Compare totals with a trusted source or prior result only when its definitions, coverage, date, and units match.
- Check whether totals are plausible for the study area and selected road classes. Plausibility is a warning check, not proof of correctness.

## 8. Expected outcomes

A well-documented measurement should provide:

- A per-feature length in a stated unit, when useful for auditing or later aggregation.
- Summary lengths at the requested level, such as total kilometres or kilometres by road class.
- A clear definition of included records and geographic scope.
- The measurement method, CRS or ellipsoid, filters, clipping approach, and treatment of duplicates and missing geometries.
- Quality-control notes and known limitations.

Report precision conservatively. Road geometry accuracy, source scale, positional quality, and feature definitions usually matter more than the number of decimal places in a calculation.