# Python GIS Data Testing

## Purpose

Use this skill to design, implement, and review automated tests for geospatial data and GIS workflows in Python. It covers vector data, raster data, coordinate reference systems (CRSs), spatial relationships, transformations, file I/O, and reproducibility.

The goal is not merely to confirm that code runs. Tests should verify that spatial data has the intended meaning, structure, location, and numerical properties.

## Core principles

1. **Test geospatial meaning, not only Python types.** A valid `GeoDataFrame` can still have the wrong CRS, misplaced coordinates, invalid geometries, incorrect attributes, or missing features.
2. **Make coordinate assumptions explicit.** State the CRS, coordinate order, units, and axis-order expectations wherever they matter.
3. **Choose tolerances from the use case.** Floating-point and reprojection differences are normal. Do not use arbitrary tolerances or exact equality for computed coordinates.
4. **Separate data-quality tests from workflow tests.** Test input requirements, transformation behavior, and output contracts independently where practical.
5. **Use small, purpose-built fixtures.** Construct tiny datasets with known geometries and values so expected results are easy to calculate and inspect.
6. **Verify outputs independently.** Where possible, check an operation using a different invariant or method from the one used to produce it.
7. **Do not silently repair data in a test.** If production code repairs or filters data, test that behavior explicitly and record what changed.

---

## Recommended testing workflow

For each dataset or GIS operation:

1. **Define the contract**
   - Required columns and data types
   - Geometry type and dimensionality
   - Expected CRS and coordinate units
   - Null, empty, and invalid-geometry policy
   - Spatial or numerical invariants
   - Output behavior for edge cases

2. **Inspect the data before writing assertions**
   - Check row and feature counts.
   - Inspect CRS, bounds, geometry types, nulls, and empty geometries.
   - For rasters, inspect dimensions, transform, CRS, band count, dtype, nodata, and masks.

3. **Choose the test level**
   - Unit tests for small functions, geometry operations, and calculations
   - Integration tests for reading, writing, reprojection, and multi-step workflows
   - Data-validation tests for supplied or generated datasets
   - Regression tests for known outputs or important invariants

4. **Build deterministic fixtures**
   - Prefer synthetic geometries and arrays with analytically known results.
   - Avoid depending on changing external services or large production datasets in unit tests.
   - Pin or record relevant library versions for sensitive workflows.

5. **Assert both expected results and failure behavior**
   - Test valid inputs.
   - Test malformed, missing, empty, or mismatched inputs when those cases are part of the contract.
   - Confirm that failures are explicit and informative.

6. **Review test sensitivity**
   - Ask whether the test would fail if the CRS were wrong, coordinates were swapped, a feature were omitted, or the wrong spatial predicate were used.
   - Avoid assertions that merely repeat implementation details.

---

## Common Python tools

- **pytest**: test runner, fixtures, parametrization, exception assertions
- **GeoPandas**: vector data structures and common spatial operations
- **Shapely**: geometry construction, predicates, validity, and spatial operations
- **pyproj**: CRS inspection and coordinate transformations
- **Rasterio**: raster datasets, transforms, masks, and windowed I/O
- **NumPy**: numerical comparisons and raster-array checks
- **xarray / rioxarray**: labeled multidimensional raster workflows
- **Fiona / GDAL**: vector and raster file I/O, often used underneath higher-level libraries

Check the installed versions before relying on version-specific behavior. For example, some Shapely operations and GeoPandas APIs differ between major versions.

---

## Vector data tests

### 1. Schema and basic structure

**When to apply:** For every input and output layer with a defined data contract.

Check required columns, identifier uniqueness, geometry presence, row counts where fixed, and expected types.

```python
import geopandas as gpd

def test_parcels_schema(parcels: gpd.GeoDataFrame) -> None:
    assert "parcel_id" in parcels.columns
    assert "land_use" in parcels.columns
    assert parcels.geometry.name in parcels.columns
    assert parcels["parcel_id"].notna().all()
    assert parcels["parcel_id"].is_unique
```

If row counts can legitimately vary, prefer bounds, known keys, or business rules over a brittle exact count.

For data types, account for formats that may load integer fields as floating-point because of null values. Test the intended semantic type or conversion behavior rather than assuming a file format preserves every dtype exactly.

### 2. CRS and coordinate interpretation

**When to apply:** Before distance, area, buffering, overlay, spatial indexing, raster-vector interaction, or any operation involving coordinate units.

```python
def test_parcels_have_expected_crs(parcels: gpd.GeoDataFrame) -> None:
    assert parcels.crs is not None
    assert parcels.crs.to_epsg() == 26910
```

Prefer comparing CRS objects when the expected CRS is known and may not have an EPSG code:

```python
from pyproj import CRS

expected = CRS.from_user_input("EPSG:26910")
assert CRS.from_user_input(parcels.crs).equals(expected)
```

Important distinctions:

- A CRS label does not transform coordinates. Assigning a CRS and reprojecting are different operations.
- Use `set_crs` only when coordinates are already known to be in that CRS and the CRS metadata is absent or incorrect.
- Use `to_crs` to transform coordinates into another CRS.
- Geographic coordinates are commonly in degrees. Do not interpret degree distances or areas as metres or square metres.
- A CRS may use unusual axis conventions. For direct coordinate transformations, use explicit axis-order handling where appropriate.

Coordinate transformations should be tested with known control points or known bounds, not only by checking that the output CRS metadata changed:

```python
from pyproj import Transformer

def test_known_coordinate_transformation() -> None:
    transformer = Transformer.from_crs(
        "EPSG:4326", "EPSG:3857", always_xy=True
    )
    x, y = transformer.transform(-123.1, 49.25)

    assert x < 0
    assert y > 0
    assert abs(x) > 1_000_000
```

For production workflows, use a suitable local projected CRS for metric measurements. Verify that the selected CRS is appropriate for the area and purpose; no single projected CRS is suitable for every region.

### 3. Geometry type, emptiness, and validity

**When to apply:** Before spatial operations, when accepting user-provided geometry, or when exporting data to formats with geometry constraints.

```python
def test_polygon_geometries_are_usable(polygons: gpd.GeoDataFrame) -> None:
    assert polygons.geometry.notna().all()
    assert (~polygons.geometry.is_empty).all()
    assert polygons.geometry.is_valid.all()
    assert polygons.geom_type.isin(["Polygon", "MultiPolygon"]).all()
```

Distinguish the following:

- **Missing geometry:** `None` or null
- **Empty geometry:** a geometry object with no coordinates
- **Invalid geometry:** violates geometry rules, such as a self-intersecting polygon
- **Unexpected geometry type:** for example, a line where polygons are required

Do not assume that all GIS formats or operations handle these cases identically. Test the expected policy: reject, preserve, filter, or repair.

If production code repairs geometries, test both that the repaired outputs satisfy the contract and that the repair does not unexpectedly alter feature counts or geometry types. `make_valid` behavior can vary by geometry and library version; repair may return a collection or a different geometry type.

### 4. Spatial predicates and relationships

**When to apply:** For clipping, selection, joins, containment checks, adjacency, and other relationship logic.

Use tiny fixtures where the expected relationships are unambiguous. Include boundary cases because predicates such as `contains`, `covers`, `within`, and `intersects` have different boundary behavior.

```python
from shapely.geometry import Point, Polygon

def test_point_boundary_predicates() -> None:
    polygon = Polygon([(0, 0), (2, 0), (2, 2), (0, 2)])
    boundary_point = Point(0, 1)
    interior_point = Point(1, 1)

    assert polygon.contains(interior_point)
    assert not polygon.contains(boundary_point)
    assert polygon.covers(boundary_point)
    assert polygon.intersects(boundary_point)
```

When testing a spatial join or overlay:

- Assert the expected matching feature IDs, not only the output row count.
- Test points on boundaries and geometries that do not intersect, if relevant.
- Check for duplicate matches when a feature may intersect multiple features.
- Verify the chosen join predicate and whether boundary points should count.

Spatial indexes generally produce candidate matches that should then be checked with the exact predicate. Do not treat bounding-box overlap alone as proof of geometric intersection.

### 5. Area, length, distance, and buffers

**When to apply:** Whenever a workflow calculates measurements or creates buffers.

Assertions should specify units, CRS, and tolerance. In a projected CRS with metre units, area is generally in square metres and length in metres; confirm the CRS units rather than assuming them.

```python
import pytest
from shapely.geometry import box

def test_projected_polygon_area() -> None:
    square = box(0, 0, 10, 10)
    assert square.area == pytest.approx(100.0)
```

This geometry-only example assumes coordinates already represent metres. For GeoPandas calculations, also assert the input CRS and verify that it uses appropriate units.

For buffer tests, check a stable property such as approximate distance from the original geometry to the buffer boundary, or the expected area for a simple geometry. Avoid exact coordinate comparisons if the result depends on curve approximation, precision settings, or library versions.

### 6. Geometry equality and tolerance

Exact geometry equality is often too strict for results affected by coordinate precision, vertex ordering, or reprojection.

Choose the comparison that matches the requirement:

- Compare geometry types and key attributes for broad output contracts.
- Compare topological equality when coordinate ordering should not matter.
- Compare distances or coordinates within a stated tolerance when numerical proximity matters.
- Compare normalized or rounded representations only if that normalization is part of the data contract.

For numeric arrays or coordinates, use explicit tolerances:

```python
import numpy as np

np.testing.assert_allclose(
    actual_coordinates,
    expected_coordinates,
    rtol=0,
    atol=1e-6,
)
```

The tolerance must reflect the coordinate units and expected computational error. A tolerance appropriate in degrees may be inappropriate in metres.

### 7. Topology and coverage rules

**When to apply:** For parcel fabrics, administrative boundaries, network data, or polygon coverages where features are expected to fit together.

Possible checks include:

- No unexpected overlaps
- No gaps within a defined coverage extent
- Shared boundaries align within a tolerance
- Network endpoints connect as intended
- Features fall within a permitted study area

Do not impose a no-overlap rule unless the data model requires it. Overlap may be legitimate for thematic layers or temporal data.

For coverage tests, define the area of interest and the allowed tolerance. A test that checks “no gaps” without defining an extent or permitted sliver size is underspecified.

---

## Raster data tests

### 1. Raster metadata

**When to apply:** For every raster input and output.

With Rasterio:

```python
import rasterio

def test_raster_metadata(path) -> None:
    with rasterio.open(path) as src:
        assert src.crs is not None
        assert src.width > 0
        assert src.height > 0
        assert src.count >= 1
        assert src.transform is not None
```

Also check the expected CRS, dimensions, resolution, bounds, band count, dtype, and nodata policy where they are part of the contract.

A raster’s georeferencing is determined by more than its CRS. The affine transform, width, and height define where its pixels are located. Checking CRS alone is not sufficient.

### 2. Pixel values, nodata, and masks

**When to apply:** For classification, calculations, resampling, masking, and raster exports.

Check values with awareness of:

- Nodata values and masks
- NaNs versus numeric nodata sentinels
- Integer versus floating-point output
- Scale and offset metadata
- Whether a value is stored in a band or represented by a mask

Example:

```python
import numpy as np
import rasterio

def test_raster_values(path) -> None:
    with rasterio.open(path) as src:
        band = src.read(1, masked=True)

    valid = band.compressed()
    assert valid.size > 0
    assert np.isfinite(valid).all()
    assert valid.min() >= 0
    assert valid.max() <= 100
```

Do not test only the raw array if the application relies on the raster mask. A numeric nodata sentinel may also be a legitimate value in some data models.

### 3. Pixel location and raster transforms

**When to apply:** For raster creation, reprojection, resampling, alignment, or vector-raster sampling.

Test known pixel-to-coordinate and coordinate-to-pixel relationships. Account for the fact that affine transforms usually describe pixel corners, while pixel centers are offset by half a pixel.

For alignment between rasters, check CRS, transform, width, and height—not just bounds. Two rasters can have similar bounds but different pixel grids.

### 4. Resampling and reprojection

**When to apply:** When changing raster CRS, resolution, or grid alignment.

Test properties appropriate to the resampling method:

- Nearest-neighbor resampling for categorical values should not create new class values.
- Bilinear or cubic resampling may create interpolated values and should be tested with numeric tolerances.
- Nodata regions should remain masked or be handled according to the declared policy.
- Output transform, dimensions, CRS, and bounds should match the requested target grid.

Do not compare a reprojected raster pixel-for-pixel to an unrelated grid without accounting for changed pixel locations and resampling.

---

## Vector-raster interaction tests

**When to apply:** For raster sampling, zonal statistics, rasterization, polygon masking, or mixed-format workflows.

Check:

- Both datasets have known CRSs.
- They are transformed or aligned correctly before interaction.
- The intended pixel inclusion rule is used, especially for boundaries.
- Nodata and masked pixels are handled as specified.
- Pixel center versus all-touched behavior is tested when relevant.

For small fixtures, make the raster values easy to identify (for example, a small array of distinct values) and use simple polygons that cover known cells. Assert exact sampled values or counts for that fixture.

---

## File I/O and format round-trip tests

**When to apply:** For workflows that read or write GeoPackage, GeoJSON, Shapefile, GeoTIFF, or other persistent formats.

A round-trip test should verify the properties the format is expected to preserve:

- Feature or band count
- CRS
- Geometry types and non-null status
- Required attributes and identifier values
- Raster transform, dimensions, dtype, nodata, and masks
- Numerical values within a format-appropriate tolerance

Do not assume exact schema preservation across all formats. Some formats limit field names, integer ranges, geometry types, null handling, or precision. Test the actual target format and document accepted limitations.

Use temporary directories and isolated test paths:

```python
def test_geopackage_round_trip(tmp_path, input_gdf):
    output = tmp_path / "result.gpkg"
    input_gdf.to_file(output, driver="GPKG")

    loaded = gpd.read_file(output)

    assert len(loaded) == len(input_gdf)
    assert loaded.crs == input_gdf.crs
    assert set(loaded["parcel_id"]) == set(input_gdf["parcel_id"])
    assert loaded.geometry.notna().all()
```

For geometry comparisons after serialization, use a comparison appropriate to the required precision rather than relying blindly on exact object equality.

---

## Pytest practices

### Fixtures

Use fixtures to share small, deterministic inputs:

```python
import geopandas as gpd
import pytest
from shapely.geometry import Point

@pytest.fixture
def sample_points():
    return gpd.GeoDataFrame(
        {"id": [1, 2]},
        geometry=[Point(0, 0), Point(1, 1)],
        crs="EPSG:3857",
    )
```

Fixtures should be small enough that expected results can be checked manually.

### Parametrization

Use parametrization for expected variations, including valid and invalid geometry cases, multiple CRS inputs, and boundary conditions.

```python
import pytest
from shapely.geometry import Point, Polygon

@pytest.mark.parametrize(
    ("point", "expected"),
    [
        (Point(1, 1), True),
        (Point(3, 3), False),
    ],
)
def test_point_inside_polygon(point, expected):
    polygon = Polygon([(0, 0), (2, 0), (2, 2), (0, 2)])
    assert polygon.contains(point) is expected
```

### Exceptions and validation failures

Test failures when invalid input is part of the supported contract:

```python
import pytest

def test_rejects_missing_crs():
    with pytest.raises(ValueError, match="CRS"):
        process_spatial_data(data_without_crs)
```

Prefer clear, stable exception types and messages in production code. Avoid tests that depend on incidental low-level error wording from GDAL or another dependency unless that wording is intentionally part of the interface.

---

## Common errors and how to prevent them

| Error | Why it happens | Prevention or verification |
|---|---|---|
| Coordinates are mislabeled with the wrong CRS | Metadata assignment is mistaken for reprojection | Test known coordinates, bounds, and CRS; distinguish `set_crs` from `to_crs` |
| Latitude and longitude are swapped | Coordinate order is implicit or inconsistent | Use known control points; make axis order explicit, such as `always_xy=True` where appropriate |
| Area or distance is calculated in degrees | Data is in a geographic CRS | Assert projected CRS and units before measurement |
| Empty and null geometries are treated alike | They represent different data states | Test null, empty, and invalid geometries separately |
| Boundary features are omitted or duplicated | `contains`, `covers`, `intersects`, and join behavior differ | Add explicit boundary fixtures and assert matched IDs |
| A test passes despite missing features | It checks only the output type or broad count | Assert expected identifiers, attributes, and spatial relationships |
| A raster appears aligned but is shifted | CRS or bounds were checked without the affine transform | Compare transform, dimensions, resolution, and grid alignment |
| Nodata values contaminate results | Masks, NaNs, and sentinel values are confused | Test valid-data masks and the intended nodata policy |
| Exact coordinate assertions fail unpredictably | Floating-point rounding, reprojection, or format precision | Use documented absolute tolerances in known units |
| Geometry repair changes output type or feature count | Repair may split or restructure geometries | Test post-repair type, count, validity, and intended preservation rules |
| File round-trip tests are brittle | Formats alter precision or schema details | Assert the contract, not undocumented serialization details |
| Tests pass only on one environment | GDAL, PROJ, GEOS, or package versions differ | Record versions, use controlled environments, and avoid fragile implementation-specific checks |

---

## Test design checklist

Before accepting a geospatial test suite, verify that it addresses the applicable items below:

- [ ] Required columns, identifiers, and data types
- [ ] Expected CRS and known coordinate interpretation
- [ ] Null, empty, invalid, and unexpected geometry types
- [ ] Spatial predicate behavior, including boundary cases
- [ ] Units and tolerances for measurements
- [ ] Raster dimensions, transform, CRS, values, and masks
- [ ] Vector-raster alignment and nodata handling
- [ ] File round-trip behavior for supported formats
- [ ] Failure behavior for missing or inconsistent inputs
- [ ] Independent checks of outputs and key invariants
- [ ] Deterministic fixtures and isolated temporary files
- [ ] Relevant Python and geospatial-library versions

## Expected outcomes

A well-tested geospatial workflow should produce results that:

- Satisfy an explicit schema and CRS contract.
- Contain usable geometries or rasters according to the declared policy.
- Preserve intended attributes, feature identities, and spatial relationships.
- Use correct units, coordinate order, and raster grid alignment.
- Handle boundaries, nodata, and numerical tolerances predictably.
- Fail clearly when inputs violate required assumptions.
- Remain verifiable using small fixtures, known control values, and documented invariants.

## Verification standard

A test result is credible when the test can explain **what spatial property is being verified**, **which assumptions make the assertion valid**, and **why the chosen tolerance or predicate is appropriate**. When any of those cannot be stated clearly, refine the data contract or add a more informative fixture before trusting the test.