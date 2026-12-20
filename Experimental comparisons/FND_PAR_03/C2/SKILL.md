# Python GIS polygon shape analysis

## Purpose and boundaries

Use this skill to analyze the geometry of polygon features with Python (typically GeoPandas, Shapely, pyproj). It supports dataset review, feature-level area/perimeter and shape descriptors, comparison, and validation. First clarify the question: a measure of boundary complexity, compactness, elongation, convexity, or size are different objectives. Do not produce an indiscriminate metric catalogue or infer domain thresholds. This describes geometric shape, not ecological function, cadastral/legal area, or statistical significance.

Assume 2D vector polygon data unless stated otherwise. Shapely and GeoPandas operations are planar: Z is ignored. State assumptions about feature meaning, holes, multipart handling, projection, and scale. Preserve source records/geometries and key IDs; do not silently dissolve, simplify, repair, explode, or drop features.

## Geographic process determines the shape metric

**Polygon shape is a representation of a geographic process or administrative decision—not an intrinsic indicator of quality, ecological function or accessibility.** Before choosing compactness, perimeter, elongation or convexity, identify what the polygon stands for: watershed, habitat patch, lake, parcel, census area, municipal jurisdiction or a model-generated cluster. The same metric can have different scientific meaning for each.

1. **Form a process-based question:** Habitat-edge complexity may depend on fragmentation and patch scale; municipal compactness can reflect historical boundaries and shorelines; watershed elongation may relate to hydrological response but geometry alone does not establish timing. Select a descriptor only if its relationship to the actual research question is explainable.
2. **Define feature support and boundaries:** A natural coastline may be fractal-like at different mapping resolutions; a simplified census boundary and a high-resolution parcel are not comparable solely through a shape index. Inspect digitization scale, holes, islands, source geometry and whether to measure components separately.
3. **Choose measurement model and parameters:** Determine which perimeter (exterior only or holes), area, component treatment, baseline shape, and projection/geodesic method preserves the relevant geographic meaning. Decide if topology-preserving simplification or generalization is scientifically defensible before applying it.
4. **Test alternative explanations:** An extreme shape score may reflect an authentic complex boundary, an artificial sliver, a water exclusion, disjoint islands or measurement resolution. Inspect the actual polygon and source lineage before treating it as exceptional in the real world.
5. **Interpret cautiously:** Even a mathematically exact compactness index does not prove a region is efficient, accessible, sustainable or ecologically high quality without additional evidence.

**Decision record:** feature ontology and process, boundary source/scale, comparable geography, selected descriptor and formula, treatment of holes/multipart components, CRS/units, uncertainty and domain interpretation.

## Core workflow: make consequential choices explicit

### 1. Establish what each feature represents

Read the file and inspect row count, stable ID uniqueness, geometry column, CRS, geometry types, nulls, empties, validity, bounds, and attribute meaning. Confirm whether each row is an independent polygon, a multipart feature, a dissolved region, or a class/patch. A multipart geometry is one record, not automatically several observations. A polygon's interior rings are holes; perimeter generally includes exterior and hole boundaries in planar geometry measures. If the user wants only outer boundary, patch perimeter, component count, or union-area, define that explicitly.

Typical first inspection:

```python
import geopandas as gpd

gdf = gpd.read_file(path)
print(gdf.shape, gdf.crs, gdf.geometry.name)
print(gdf.geom_type.value_counts(dropna=False))
print("missing:", gdf.geometry.isna().sum(), "empty:", gdf.geometry.is_empty.sum())
print("invalid:", (~gdf.geometry.is_valid).sum())
print(gdf.geometry.is_valid_reason().value_counts(dropna=False))  # GeoPandas versions supporting this API
```

Do not trust CRS merely because it is present; a mislabeled CRS is not fixed by reprojection. If CRS is absent or suspect, resolve coordinate provenance before measurements. `set_crs` assigns/interprets CRS metadata; `to_crs` transforms coordinates. They are not interchangeable.

### 2. Select the measurement model and coordinate system

Area and perimeter from GeoPandas/Shapely are planar coordinate-space measurements. GeoPandas reports area in squared CRS units, and warns that area may be invalid in a geographic CRS using degrees. Reprojecting to an appropriate planar CRS is usual for local/regional work. Choose projection by spatial extent and objective: equal-area is appropriate when area comparability matters; a local projection suitable for distances/shape may be appropriate for perimeter-based metrics. A projected CRS is not automatically distortion-free. Avoid assuming Web Mercator gives ground-accurate measurements. For large extents, high accuracy, or legal requirements, use an explicitly suitable method (often ellipsoidal geodesic area/perimeter via `pyproj.Geod`) and verify its conventions.

`gdf.estimate_utm_crs()` can be a starting point for compact local data, not a global default. For features spanning zones, regions, or the antimeridian, choose a projection/method per analytical scope rather than applying one local UTM indiscriminately. Record CRS identifier, units, projection rationale, and planar/geodesic method. Do not compare raw area/perimeter from different CRSs without normalization/justification.

```python
# Example only: use only after checking local extent and suitability.
metric_crs = gdf.estimate_utm_crs()
gdf_m = gdf.to_crs(metric_crs)
gdf_m["area"] = gdf_m.geometry.area       # squared CRS units (m² if CRS units are metres)
gdf_m["perimeter"] = gdf_m.geometry.length  # CRS linear units
```

A useful warning: a unitless-looking ratio is not automatically projection-independent. For example, perimeter divided by square root of area is scale-invariant under uniform scaling, but can still shift due to projection distortion and representation scale.

### 3. Validate and decide on repairs before measuring

Check `is_valid`, `is_valid_reason`, null/empty geometries and geometry types. Invalid ring self-intersections can make overlay, area, or perimeter results misleading or inconsistent. A repair such as Shapely `make_valid` may split a feature or return a `GeometryCollection` containing lines/other non-polygonal pieces. It does not promise the intended interpretation. Keep originals and put repaired geometry in a separate column/copy; compare validity, type, component count, area, perimeter, and representative maps before deciding what is retained. If extracting polygonal parts, disclose it and decide what happens to collapsed parts. Avoid treating `buffer(0)` as a universally safe repair.

For multipart geometries, decide whether the analysis unit is the whole feature or each component. Whole-feature area/perimeter/compactness describes the aggregate geometry; summing component perimeters differs from the boundary length of their union if parts touch/overlap. Explode only when component-level observations are wanted, and retain a parent ID. Do not count interior rings as independent polygons.

### 4. Choose metrics for the question, not the other way around

Compute raw area and perimeter as supporting quantities, with units. Then select only relevant descriptors. Formulas below assume valid, positive-area polygonal geometry in a meaningful planar coordinate system. Names and conventions vary across packages; report your exact formula.

| Question | Useful descriptor | Definition and interpretation | Important caveat |
|---|---|---|---|
| How much area/edge? | Area `A`; perimeter `P` | `A` in CRS units²; `P` in CRS units | Size, projection and hole convention matter. |
| Boundary complexity relative to size? | Square-standardized shape index | `P / (4 * sqrt(A))`; equals 1 for a square and increases with boundary complexity relative to the square reference | Not a universal irregularity score; digitizing resolution, holes and geometry validity affect perimeter. Other standards can differ. |
| How compact relative to a circle? | Isoperimetric compactness | `4*pi*A/P**2`; 1 for a circle, lower for less compact shapes | A different convention from square-standardized shape index. Do not label both simply “compactness” without formula. |
| Is it elongated? | Minimum rotated rectangle (oriented envelope) side ratio | Long side / short side, >=1; 1 for square envelope | Envelope includes empty space; near-square shapes may have unstable orientation. Degenerate geometry needs handling. |
| How much does it fill a rectangle? | Rectangularity | `A / area(minimum_rotated_rectangle)`; normally (0,1] for nondegenerate polygon | Captures envelope fill, not just elongation. |
| Is the outline concave relative to its hull? | Solidity/convexity ratio | `A / area(convex_hull)`; normally (0,1] for positive area | Hull removes concavities; holes lower A while hull ignores them. It is not a boundary-fractal measure. |
| Does shape differ in position or detailed outline? | Centroid, Hausdorff/Frechet distances, overlap | Use only with a clearly defined alignment, coordinate system and comparison objective | These answer different questions; centroid is not a shape metric by itself. |

Perimeter/area (`P/A`) is easy to compute but is size-dependent: for geometrically similar features, increasing size decreases the ratio. A square-standardized shape index corrects this simple size dependence, not all scale/resolution effects. Be cautious with fractal-dimension estimates and highly detailed boundaries: digitizing/map resolution and estimator assumptions are consequential; use a defined method and scale range, not a convenient black-box label.

For comparing two features, first match CRS, preprocessing, geometry meaning, scale and definitions. If features are translated/rotated, use a translation/rotation-invariant descriptor or explicitly align them. For distributions across a dataset, show descriptive distributions and outliers; do not turn a metric into a causal or significance claim without an appropriate statistical design.

## Implementation pattern

This small Shapely helper computes common planar descriptors for one geometry. It expects a projected, valid, non-empty Polygon or MultiPolygon; it fails clearly for unsupported inputs and returns `None` for ratios that cannot be defined. The helper deliberately does not assign a CRS or repair geometry. It is a transparent starting pattern, not a CRS/validity validator for a full dataset.

```python
import math


def polygon_shape_metrics(geom):
    """Planar metrics for a valid, non-empty Shapely Polygon/MultiPolygon.

    Units are inherited from coordinate values. Use an appropriate projected
    CRS first. A None ratio denotes a degenerate/undefined denominator.
    """
    if geom is None or geom.is_empty:
        raise ValueError("geometry is missing or empty")
    if geom.geom_type not in ("Polygon", "MultiPolygon"):
        raise TypeError(f"expected Polygon/MultiPolygon, got {geom.geom_type}")
    if not geom.is_valid:
        raise ValueError("geometry is invalid; inspect and handle explicitly")

    area = float(geom.area)
    perimeter = float(geom.length)
    hull_area = float(geom.convex_hull.area)
    min_rect = geom.minimum_rotated_rectangle
    rect_area = float(min_rect.area)
    result = {
        "area": area,
        "perimeter": perimeter,
        "perimeter_area_ratio": perimeter / area if area > 0 else None,
        "square_shape_index": perimeter / (4.0 * math.sqrt(area)) if area > 0 else None,
        "circular_compactness": 4.0 * math.pi * area / (perimeter ** 2) if perimeter > 0 else None,
        "solidity": area / hull_area if hull_area > 0 else None,
        "rectangularity": area / rect_area if rect_area > 0 else None,
        "elongation": None,
    }
    # For a nondegenerate rectangular envelope, its four exterior edge lengths
    # yield two unique side lengths. Handle lines/points/collapsed envelopes.
    if min_rect.geom_type == "Polygon" and rect_area > 0:
        coords = list(min_rect.exterior.coords)
        sides = [math.hypot(coords[i + 1][0] - coords[i][0],
                            coords[i + 1][1] - coords[i][1]) for i in range(4)]
        positive = [s for s in sides if s > 0]
        if len(positive) == 4:
            lo, hi = min(positive), max(positive)
            result["elongation"] = hi / lo if lo > 0 else None
    return result
```

A tested reusable implementation is also provided beside this skill as [`shape_metrics.py`](shape_metrics.py). It accepts a Shapely geometry (or WKT string for reproducible small tests) and retains the same explicit valid/non-empty planar-input assumptions. It is a small helper, not a dataset ingestion/CRS/repair pipeline.

For a GeoDataFrame, preserve key alignment explicitly and do not lose IDs while transforming:

```python
import pandas as pd

# Start with unique stable IDs or create a documented temporary key.
work = gdf[["feature_id", gdf.geometry.name]].copy()
work = work.to_crs(metric_crs)
metrics = work.geometry.map(polygon_shape_metrics)
metric_df = metrics.apply(pd.Series)
out = work.drop(columns=work.geometry.name).join(metric_df)
```

Validate that IDs are unique before joins; if they are not, use a row key or a deliberate one-to-many parent/component key. Check library versions before depending on particular newer APIs (e.g., `GeoSeries.is_valid_reason`, `make_valid`, or coverage validity methods).

### Geography-driven diagnosis of unexpected metrics

Map extreme perimeter, compactness and elongation results alongside the underlying boundaries and source generalization where feasible. Compare a multipart island group, a polygon containing water or interior holes, a narrow sliver and two otherwise similar regions digitized at different scales when relevant. Investigate whether changing projection, repair or simplification alters the geographic rank. If an apparently fragmented area arises from administrative segmentation rather than physical fragmentation, report that distinction. Independently verify the formula, but do not treat mathematically valid scores as evidence of landscape function or spatial equity.

## Expected outputs and verification

A sound result should retain one row per intended analytical unit (unless explicitly exploded), stable IDs, CRS/method metadata, named metric columns with formulas/units, and a data-quality summary. Include invalid/missing/empty/zero-area counts; do not silently turn their metrics into zero. Explain null ratios as undefined and exclude/retain records according to the question, not convenience. Give compact summary statistics and inspect maps/examples of unusual values. Report any repair, filtering, projection, or component treatment.

Check correctness at several levels:

1. **Input checks:** CRS and units make sense; IDs and row count are accounted for; geometry type, validity and missing/empty counts are summarized.
2. **Analytical unit checks:** square side 10 in projected coordinate units gives `A=100`, `P=40`, square index 1, circular compactness `pi/4`, solidity 1, rectangularity 1, elongation 1. A rectangle 2 by 10 has index `12/(4*sqrt(20)) > 1` and elongation 5. A polygon with a hole should have lower area and greater perimeter than the same exterior-only polygon under standard boundary-length semantics.
3. **Invariants:** area/perimeter nonnegative; for positive-area polygon, square index >=1 (up to floating tolerance), circular compactness <=1, solidity/rectangularity <=1. Ratios should be finite when defined. Treat violations as a prompt to investigate, not to clip values silently.
4. **Sensitivity:** confirm rotation/translation do not change scalar shape metrics; uniform scaling preserves scale-normalized ratios but changes area/perimeter; inspect whether small boundary perturbations materially change perimeter-based complexity. For projection-sensitive work, compare an alternative appropriate method on representative features.
5. **Postprocessing:** compare before/after repair metrics and type counts; verify IDs, row alignment and output count after joins, explode, filtering and writing/reading files. Independently recalculate a sample or hand-check known shapes.

Visualization is an important diagnostic, not a proof: map selected original and repaired geometries, holes and extreme metric cases at a suitable scale. Distinguish true geometric complexity from data noise, boundary digitizing, slivers, duplicate records, overlaps, and artifacts. If polygons represent a complete coverage, assess overlaps/gaps separately from individual polygon shape.

## Frequent failure modes

- **Area in degrees:** GeoPandas returns coordinate-space planar measurements; degrees are not square metres. Reproject or use geodesic calculations.
- **Wrong CRS relabeling:** assigning a CRS without transforming coordinates produces plausible-looking but false measurements. Establish coordinate provenance.
- **Blind UTM/Web Mercator choice:** projection is tied to region and objective; confirm extent and distortion.
- **Silent invalid-geometry repair:** `make_valid` can change type, component count, area, and even return non-polygon parts. Preserve and audit both versions.
- **Confusing area and shape:** raw perimeter-area ratio changes with size; report normalized descriptors and raw size separately when needed.
- **Metric name without formula:** compactness, elongation and shape index have multiple definitions. Give formula, units, hole/multipart convention and software/version.
- **Inconsistent unit of analysis:** splitting multipolygons or dissolving features alters results. Preserve parent IDs and state aggregation.
- **Ignoring holes, rings or coverage context:** a hole adds boundary and subtracts area; adjacent patch edges may or may not count depending on the question. Define boundary semantics.
- **Assuming all ratios are valid:** null/empty/zero-area or degenerate geometries create undefined denominators or non-polygonal minimum rectangles. Preserve missing/undefined status and inspect.
- **Silent row mismatch:** operations can reorder, filter or explode data. Join by stable keys and verify counts/uniqueness.
- **Precision/resolution artifact:** vertex density, simplification, map scale, and slivers can dominate perimeter metrics. Do not simplify unless justified; if used, state tolerance and test sensitivity.
- **Overinterpretation:** no universal cutoffs determine “good,” “natural,” “irregular,” or “fragmented.” Interpret only in the task's context and with supporting evidence.

## Evidence and assumptions

The practical guidance uses GeoPandas documentation for planar area and CRS units; Shapely documentation warns that `make_valid` can produce `GeometryCollection`; FRAGSTATS shape-metric documentation explains size dependence of perimeter-area ratio and square-standardized shape index behavior. FRAGSTATS definitions are one convention, not a universal API standard. Exact methods and versions should be recorded. Metric formula examples and validation cases here are also transparently derived from elementary geometry; no independent benchmark study or user-supplied evaluation set was available in this build.

## Decision rules and supporting evidence

### use_metric_crs

When: A task requests physical area, perimeter, compactness, elongation, or any ratio derived from planar area/perimeter.

Action: Check that CRS is present and appropriate. For local/regional work, choose a suitable projected CRS with relevant distortion properties and linear units; compute planar metrics there. For broad extents or high-accuracy geodesic area needs, use an explicitly ellipsoidal/geodesic method or fit a suitable projection per the analysis. Never treat degrees or Web Mercator as automatically metric ground distances; record CRS, units, and method.

Limits: No single projection is universally appropriate. A local UTM estimate can be useful only for compact extents in the relevant zone; it is not a blanket global or legal-survey solution. GeoPandas/Shapely operations are planar and ignore Z.

Check: Inspect the stored CRS, axis units, projection area-of-use/distortion for the study footprint, and confirm output units. Sanity-check a known feature or compare area/perimeter to an independent geodesic calculation when accuracy or extent warrants.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html)

### repair_cautiously

When: Any polygon fails validity checks, is empty/missing, or has a type inconsistent with expected polygon-only inputs.

Action: Report counts, geometry types, and validity reasons first. Keep original geometry; if repair is warranted, create a separate repaired geometry (for example shapely.make_valid) and inspect resulting types, components, area/perimeter changes, and any collapsed/nonpolygon pieces before deciding how to retain/filter them.

Limits: Repair changes interpretation and can split polygons or return collections/lines/empty geometries. Do not automatically extract polygon pieces or treat buffer(0) as a lossless universal fix; choose behavior based on data meaning and preserve an audit trail.

Check: Recheck validity after repair, summarize before/after types and counts, and compare area/perimeter and visual examples for all material changes; verify row IDs and output records are preserved.

Sources: [Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html)

### select_descriptors

When: The analysis asks to characterize or compare polygon shape beyond reporting raw area and perimeter.

Action: Establish the geographic phenomenon and the scientific role of shape (habitat edge, hydrological form, urban parcel, or administrative geometry), source boundary scale and multipart/hole treatment before selecting metrics. Then choose descriptors tied to that question: square-standardized P/(4√A) for a declared scale-normalized perimeter contrast, elongation for shape direction, or solidity for convexity—not as universal geographic quality scores. Use elongation/orientation descriptors (e.g. minimum rotated rectangle side ratio) for elongation, and area/convex-hull-area for convexity/solidity. Treat each as an operational descriptor, not a universal ‘quality’ score.

Limits: Formulas, bounds, names, and conventions differ between libraries and disciplines. Hole treatment, multipart aggregation, resolution, vertex digitization, and scale affect results. Do not compare incompatible definitions or impose thresholds without domain basis; an oriented rectangle can be unstable for near-symmetric shapes.

Check: Record the exact formula and geometry preprocessing, calculate on a square, circle/rectangle or another analytically tractable example, and check expected bounds and behavior under scale, rotation, and added boundary detail.

Sources: [(P1) Perimeter-Area Ratio](https://fragstats.org/index.php/fragstats-metrics/patch-based-metrics/shape-metrics/p1-perimeter-area-ratio), [(P2) Shape Index](https://fragstats.org/index.php/fragstats-metrics/patch-based-metrics/shape-metrics/p2-shape-index)

### validate_metric_outputs

When: Metrics have been computed or feature rows have been filtered, transformed, repaired, exploded, or grouped.

Action: Keep a stable feature key and align outputs by index/key, not incidental row order. Explicitly handle null/empty geometries and area<=0 before ratios; preserve missing as missing rather than coercing to zero. Check bounds and formulas (area>=0, perimeter>=0, square index>=1 for positive-area polygon), inspect outliers, and test on known geometry including holes and multipart cases. Save method, CRS, software versions, repair choices, and before/after counts.

Limits: Numerical tolerance and legitimate ranges depend on CRS, geometry and library behavior; no generic outlier threshold guarantees correctness. Multipart-level metrics may use either aggregate boundary/perimeter or individual component approach; state which. A successful operation does not imply semantic validity.

Check: Run analytically known test cases (e.g. 10-by-10 square gives A=100, P=40, P/(4√A)=1), verify record count and IDs, independently recompute selected metrics, and ensure invalid results are flagged rather than silently modified.

Sources: [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.GeoSeries.area.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- This is general vector-shape guidance; no particular domain, study area, CRS, legal standard, or resolution was supplied.
- Executable helper was tested against self-authored analytical cases only (square, rectangle, hole), plus direct local edge-case checks; no independently supplied reference suite passed.
- No broad benchmark, unseen-task comparison, or independent human review established correctness or improvement over a baseline.
- The helper expects valid planar Polygon/MultiPolygon coordinates and does not validate CRS suitability, repair geometries, handle feature tables, or provide geodesic accuracy guarantees.
