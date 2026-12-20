---
name: road-length-measurements
description: Measure, summarize, clip, and validate road-network lengths with Python GIS tools. Use when calculating road mileage or kilometers from vector line data, including measurements by area or road category.
---

# Road-Length Measurements with Python GIS

## Purpose

Provide a reproducible method for measuring road centerline length from vector GIS data. Choose a measurement method appropriate to the study area, define which road records count, perform any clipping or grouping deliberately, and verify the result before reporting it.

## Core principles

1. **Define what “road length” means before calculating it.** Decide which road classes and records to include, whether overlapping records count separately, and whether the result means full feature length or length inside a boundary.
2. **Measure in an appropriate coordinate system.** Never interpret length in degrees as meters or kilometers.
3. **Treat the result as a property of the data and method.** Road centerlines, road inventory records, and unique physical road network are not always equivalent.
4. **Keep full precision during calculations.** Round only when presenting results.
5. **Record the CRS, method, filters, boundary rules, units, and source data.**

## What the measurement represents

A line’s length is generally its **two-dimensional horizontal centerline length**. It does not measure road width, lane-kilometers, travel distance, elevation-following distance, or road surface area. A feature with Z coordinates is normally measured in the horizontal plane; do not assume the Z values are included.

A sum of feature lengths is a **recorded-length total**. It can double-count the same physical road if records overlap, duplicate one another, or represent separate carriageways. Separate carriageways may be appropriate to count separately for lane or facility inventories, but not necessarily for unique network mileage.

## Choose a measurement method

| Situation | Recommended method | Notes |
|---|---|---|
| Local or regional study in a suitable projected CRS | Planar length in a local projected CRS, in meters | Usually convenient and efficient. A locally appropriate UTM zone is often suitable for a compact area. |
| Large, multi-zone, or continental study | Geodesic length on an appropriate ellipsoid, or a carefully selected regional projection | One UTM zone may not be suitable for a large extent. Document the method and assess projection distortion. |
| Existing data is in a projected CRS with known, appropriate units and distortion | Planar length in that CRS | Convert the CRS’s linear units to meters before reporting. |
| Data is in a geographic CRS such as longitude/latitude | Reproject to a suitable projected CRS or compute geodesic length | Geometry `.length` in a geographic CRS returns coordinate units, usually degrees, and is not a ground distance. |

### Projected length

Planar length is calculated in the projected coordinate system’s units. The CRS should be suitable for the area and purpose. For compact local studies, a local projected CRS or appropriate UTM zone is often reasonable. For broad areas, consider a regional CRS designed for the study or geodesic measurement.

Do not select a CRS solely because it uses meters. A projected CRS can use meters and still distort distances significantly for the study area.

### Geodesic length

Geodesic length measures line segments on an ellipsoid. It is useful when a single projected CRS would be unsuitable for a broad or multi-zone extent. Geodesic measurement still depends on the source geometry: it measures the paths represented by the stored vertices, not a more detailed path that is absent from the data.

## Recommended workflow

1. **Clarify the measure**
   - Identify the road classes, status, and other filters to apply.
   - Decide whether duplicate, overlapping, divided-road, and multipart records count separately.
   - Decide whether to measure complete records or only portions within a boundary.
   - Specify the output unit, commonly meters or kilometers.

2. **Inspect the inputs**
   - Confirm that the road layer contains line or multiline geometries.
   - Confirm that the CRS is defined and correct.
   - Check for null, empty, invalid, duplicate, and overlapping geometries.
   - Confirm that the boundary layer, if used, has a known CRS.
   - Review the road data’s scale, vintage, and intended interpretation.

3. **Filter deliberately**
   - Apply documented attribute filters before measuring.
   - Do not silently discard records based on a guessed meaning of a field.
   - Preserve a count of included and excluded features when the filtering materially affects the result.

4. **Clip if the question asks for length inside an area**
   - Reproject the roads and boundary to compatible CRSs before clipping.
   - Clip line geometries to the area, then measure the resulting segments.
   - If the question asks for full lengths of roads that intersect an area, select intersecting roads instead; do **not** clip them.
   - For measurements by multiple zones, clip separately by zone or use a method that assigns each road portion to the intended zone. A spatial join alone may count a road’s full length in every zone it touches.

5. **Measure**
   - Use an appropriate projected CRS for planar length, or an ellipsoid-based geodesic method.
   - Convert lengths to a consistent unit, preferably meters, and retain an unrounded numeric field.

6. **Aggregate and report**
   - Sum by the intended categories or areas.
   - State whether the total is recorded feature length, unique network length, or another defined measure.
   - Report the method, CRS or ellipsoid, filters, clipping rule, and output units.

7. **Verify**
   - Check geometry types, nulls, units, and totals.
   - Compare a sample against an independent method or known reference.
   - Investigate unexpectedly large differences before rounding or publication.

## Python implementation with GeoPandas and PyProj

The following function calculates length in meters for `LineString` and `MultiLineString` features. It supports planar measurement in a projected CRS and geodesic measurement using the source CRS’s ellipsoid.

```python
import geopandas as gpd
import numpy as np
from pyproj import CRS


def road_lengths_m(
    roads: gpd.GeoDataFrame,
    method: str = "projected",
    metric_crs=None,
) -> gpd.GeoDataFrame:
    """
    Return a copy of a line GeoDataFrame with a length_m column.

    Parameters
    ----------
    roads:
        GeoDataFrame with a defined CRS and LineString or MultiLineString
        geometries.
    method:
        "projected" or "geodesic".
    metric_crs:
        Projected CRS for planar measurement. If omitted, an estimated UTM
        CRS is used. Automatic UTM selection is intended for compact extents;
        choose a suitable CRS explicitly for larger or unusual study areas.

    Notes
    -----
    Missing geometries receive NaN. Empty line geometries receive 0.
    """
    if roads.crs is None:
        raise ValueError("Road layer has no CRS. Define its CRS before measuring.")

    result = roads.copy()
    geometry_name = result.geometry.name

    allowed = {"LineString", "MultiLineString"}
    present_types = set(
        result.geometry.dropna().geom_type.unique()
    )
    unexpected = present_types - allowed
    if unexpected:
        raise TypeError(
            f"Expected line geometries; found unsupported types: "
            f"{sorted(unexpected)}"
        )

    missing = result.geometry.isna()
    empty = result.geometry.notna() & result.geometry.is_empty
    result["length_m"] = np.nan
    result.loc[empty, "length_m"] = 0.0

    if method == "projected":
        source_crs = CRS.from_user_input(result.crs)

        if metric_crs is None:
            estimated = result.estimate_utm_crs()
            if estimated is None:
                raise ValueError(
                    "Could not estimate a UTM CRS. Supply a suitable "
                    "projected metric_crs explicitly."
                )
            metric_crs = estimated

        target_crs = CRS.from_user_input(metric_crs)
        if not target_crs.is_projected:
            raise ValueError("metric_crs must be a projected CRS.")

        # GeoPandas/Shapely length uses the target CRS coordinate units.
        # Convert those units to meters.
        axes = target_crs.axis_info
        if len(axes) < 2 or not axes[0].unit_conversion_factor:
            raise ValueError("Could not determine projected CRS units.")
        meters_per_unit = axes[0].unit_conversion_factor

        # Verify the CRS has compatible horizontal axis units.
        if (
            not axes[1].unit_conversion_factor
            or not np.isclose(
                axes[0].unit_conversion_factor,
                axes[1].unit_conversion_factor,
            )
        ):
            raise ValueError("Projected horizontal axis units are inconsistent.")

        projected = result.to_crs(target_crs)
        valid = projected.geometry.notna() & ~projected.geometry.is_empty
        result.loc[valid, "length_m"] = (
            projected.loc[valid, geometry_name].length * meters_per_unit
        )

    elif method == "geodesic":
        source_crs = CRS.from_user_input(result.crs)
        geod = source_crs.get_geod()
        geodetic_crs = source_crs.geodetic_crs
        if geodetic_crs is None:
            raise ValueError("Could not determine a geodetic CRS for the source.")

        geographic = result.to_crs(geodetic_crs)
        valid = geographic.geometry.notna() & ~geographic.geometry.is_empty

        result.loc[valid, "length_m"] = geographic.loc[
            valid, geometry_name
        ].geometry.apply(geod.geometry_length)

    else:
        raise ValueError("method must be 'projected' or 'geodesic'.")

    # Keep the missing-geometry policy explicit even if input operations change.
    result.loc[missing, "length_m"] = np.nan
    return result
```

### Example: local projected measurement

```python
# Select an appropriate local CRS for the study area.
measured = road_lengths_m(
    roads,
    method="projected",
    metric_crs="EPSG:32610",  # Example only; choose for the actual location.
)

measured["length_km"] = measured["length_m"] / 1000
```

Do not copy an example EPSG code without checking that it is suitable for the data’s location.

### Example: geodesic measurement

```python
measured_geodesic = road_lengths_m(roads, method="geodesic")
```

The geodesic method derives the ellipsoid from the input CRS. Confirm that the input CRS has the correct datum and that the CRS definition is trustworthy.

### Example: length inside a boundary

```python
if roads.crs is None or boundary.crs is None:
    raise ValueError("Both roads and boundary must have defined CRSs.")

# Use a suitable projected CRS for clipping and subsequent planar measurement.
analysis_crs = "EPSG:32610"  # Example only; choose for the study area.

roads_projected = roads.to_crs(analysis_crs)
boundary_projected = boundary.to_crs(analysis_crs)

# Clip to the boundary: output geometries represent only portions inside it.
clipped = gpd.clip(roads_projected, boundary_projected)

measured_inside = road_lengths_m(
    clipped,
    method="projected",
    metric_crs=analysis_crs,
)
```

Check boundary validity and confirm the intended clipping semantics before using this pattern. If boundaries overlap and roads are clipped separately for each boundary, the same road portion may contribute to multiple zone totals. That can be correct for overlapping reporting areas, but it is not a non-overlapping partition.

### Example: grouped totals

```python
# Sum feature lengths by a road classification field.
totals_m = (
    measured
    .groupby("road_class", dropna=False)["length_m"]
    .sum(min_count=1)
)

totals_km = totals_m / 1000
```

Choose grouping fields that match the reporting question. For zone totals, first create the appropriate zone-specific clipped road segments; assigning a full road’s length to every intersected zone will overstate zone-level totals.

## CRS and geometry guidance

- **`set_crs` assigns CRS metadata; it does not reproject coordinates.** Use it only when the coordinates are already in that CRS and the metadata is missing or incorrect. Use `to_crs` to transform coordinates.
- A missing or incorrect CRS makes measurement results unreliable. Do not guess based only on coordinate magnitudes if authoritative metadata is available.
- GeoPandas and Shapely planar `.length` use coordinate units and do not automatically calculate ellipsoidal ground distance.
- Reprojection transforms stored vertices. If a long segment is represented by only two endpoints, the transformed geometry may not represent the intended curved path precisely. Densification may be needed for some transformations or long geodesic segments.
- Features crossing the antimeridian or spanning very large regions require special care; standard projection workflows may behave unexpectedly.
- Automatic UTM estimation is a convenience for compact extents, not a universal CRS-selection strategy.
- CRS unit conversion matters: a projected CRS may use feet rather than meters. The code converts the projected coordinate unit to meters.

## Common errors and how to avoid them

| Error | Why it matters | Prevention |
|---|---|---|
| Calculating `.length` in longitude/latitude | The result is in angular units, not meters | Reproject appropriately or use ellipsoidal geodesic measurement |
| Using `set_crs` to convert coordinates | Coordinates remain unchanged but are relabeled | Use `to_crs` for coordinate transformation |
| Choosing a projected CRS unsuitable for the extent | Scale distortion can bias the measurement | Select a CRS for the study area and measurement purpose |
| Ignoring CRS units | A value of `1000` may mean feet, meters, or another unit | Inspect CRS axis units and convert explicitly |
| Clipping when the request is for full lengths of intersecting roads | The output contains partial lengths, not full feature lengths | Clarify the question: full features or portions inside the area |
| Using a spatial join to calculate zone lengths | Full features can be counted in every intersected zone | Clip or otherwise allocate road portions to zones |
| Summing duplicate or overlapping records unknowingly | The same physical road can be counted multiple times | Inspect duplicates and overlaps; define the counting rule |
| Counting divided carriageways without stating the convention | Centerline totals may represent separate road facilities | Document whether each carriageway is counted separately |
| Dropping multipart or empty features silently | Results become hard to reproduce and explain | Inspect geometry types; define how empty and null geometries are handled |
| Rounding each feature before summing | Small rounding errors accumulate | Sum full-precision lengths and round only for display |
| Assuming line length includes elevation | Standard 2D length generally ignores Z | State that the measure is horizontal, or implement a deliberate 3D method |

## Assumptions and limitations

- Road geometries are intended to represent the features being measured, typically road centerlines.
- The CRS metadata is correct and the source coordinates use that CRS.
- The chosen projection or ellipsoid is appropriate for the study extent.
- The measured result is based on the available vertices and line representation.
- Unless explicitly addressed, the analysis does not deduplicate overlapping records or infer the unique physical road network.
- Lengths are horizontal, two-dimensional measurements; grade, elevation, road width, and lane count are not incorporated.
- A total may reflect the data provider’s segmentation and record conventions. Splitting one road into more features should not change a simple sum, but duplicate or overlapping features can.

## Verification checklist

Before accepting a result:

1. **CRS check:** Confirm the input CRS is present and correct; confirm the measurement CRS is appropriate.
2. **Geometry check:** Count null, empty, and unexpected geometry types. Review invalid or suspicious features.
3. **Unit check:** Confirm that the reported values are meters, kilometers, or another explicitly stated unit.
4. **Range check:** Inspect minimum, maximum, and distribution of feature lengths. Investigate implausible values, zero-length records, and unusually long features.
5. **Count check:** Record feature counts before and after filters, clipping, and geometry processing. Clipping can split features and increase row counts.
6. **Sum check:** Confirm that grouped totals reconcile with the measured feature-level total when grouping categories are exhaustive and mutually exclusive.
7. **Independent-method check:** For a representative sample, compare projected and geodesic lengths. Differences should be plausible for the area and projection. A large difference warrants investigation, not automatic averaging.
8. **Visual check:** Map a sample of long, clipped, multipart, or otherwise unusual features against the boundary and source layer.
9. **Duplicate check:** Inspect exact duplicates and spatial overlaps if the result is intended to represent unique physical network length.
10. **Reproducibility check:** Save the method, CRS, filters, data source and date, clipping rule, and aggregation logic with the output.

## Expected outcomes

A successful analysis produces:

- A feature-level length field in a documented unit, with an explicit policy for null and empty geometries.
- Optional category or zone totals that follow the stated counting and clipping rules.
- Results traceable to their source data, CRS, measurement method, filters, and reporting convention.
- Verification evidence sufficient to detect unit mistakes, projection issues, unintended clipping, and double-counting.