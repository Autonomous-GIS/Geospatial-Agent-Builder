# Python geospatial data testing

## Purpose and boundaries

Use this skill to design evidence-based tests for geospatial datasets, transformations, analytical outputs, and file exports in Python. First identify **what is under test**, the contract, the software versions, and a credible expected-result source. A valid file or valid geometry is not necessarily in the right place or analytically correct. Separate (1) data-quality assertions, (2) algorithm/unit tests, (3) format round-trip/integration checks, and (4) end-to-end acceptance tests. Do not invent application-specific topology, precision, CRS, resolution, nullability, or tolerances.

Assume a Python stack such as pytest, GeoPandas/Shapely/PyProj for vector data and Rasterio/NumPy for rasters, but discover project pins and installed optional dependencies. APIs evolve; consult the installed version's docs. Tests should be deterministic, small enough for CI, and representative of edge cases. For large data, inspect metadata and process windows/chunks rather than loading everything solely to test it.

## Geographic meaning is the source of test requirements

**A GIS test should fail when the computed result is geographically wrong, even if its arrays, geometry types and file metadata look valid.** Specify what exists in the landscape or population, which spatial relationships and units are important, and which real-world outcomes the analytical method is intended to preserve.

1. **Identify the geographic ontology:** Determine whether a feature is a measured site, road/network connection, administrative area, modeled raster cell or a record that stands for a larger observation support. Do not test solely against geometry type or coordinate structure.
2. **Make the process explicit:** A nearest hospital test may need travel-network connectivity, a road intersection test must distinguish overpasses from true junctions, a raster resampling test must preserve categorical meaning, and polygon aggregation must respect source denominator and boundary conditions.
3. **Derive scientific invariants before software assertions:** Examples include conservation of eligible counts on a complete non-overlapping area system, no artificial connections across barriers, correct relationship at boundaries, supported geographic units, and preservation of raw unknown/suppressed values. Apply invariants only where the task definition genuinely guarantees them.
4. **Construct adversarial geographic fixtures:** Include holes, narrow polygons, dateline/polar regions when relevant, multipart and boundary-crossing features, disconnected networks, mixed observation periods, source-area changes and no-data gaps. Do not use synthetic geometry that omits the phenomenon's difficult cases.
5. **Test geographically structured errors:** Map mismatches and inspect whether they concentrate near boundaries, tiles, terrain or under-observed areas. A library assertion of equality checks representation; it is not necessarily evidence of ecological, network or population validity.

**Test contract:** substantive geographic question, source observations, expected spatial relation/measure, correct units/support, independent oracle, tolerances tied to source accuracy, and a documented geographic failure that tests must detect.

## Decide the test oracle before writing assertions

For every requirement, start with the geographic phenomenon, observed entity, spatial/temporal support and intended physical or social interpretation. Derive the valid spatial relation or measurement and its invariant from that meaning; only then record input assumptions, output units/CRS/grid, a scientifically justified tolerance and independent evidence for the expected result. Prefer documented specifications, a reviewed hand-computed fixture, known control points, or an independently implemented calculation. Comparing a function to its own output, checking that it runs, or drawing a plausible map is weak evidence. Include positive and negative cases, boundaries, empty inputs, nulls/nodata, and cases where a plausible-looking wrong result should fail. Parametrize independent cases with pytest; isolate slow/optional integration tests and temporary files.

Choose comparison semantics intentionally. GeoPandas' `assert_geodataframe_equal` can check CRS, geometry, types, and can optionally ignore row/column ordering or normalize geometry; do not weaken options without confirming order is irrelevant. Topological equality, exact coordinate equality, and equality within tolerance are distinct claims. If geometry order is semantically irrelevant, canonicalize or compare by stable IDs; if ordering matters, preserve and test it. See recorded rule `gdf_compare`.

## Vector data: choose checks that match the contract

1. **Read and schema:** verify expected layer, required fields, types, nullability, uniqueness/stable identifiers, row counts or justified ranges, and geometry column. Check empties and missing geometries separately. Shapefile field truncation, DBF type coercion, encoding, and multi-file sidecars can make an export differ from in-memory data.
2. **CRS and location:** verify CRS metadata is present and expected, units/axis interpretation and area of use make sense, and bounds/control features match independently known geography. CRS metadata only describes coordinates; it cannot prove coordinates were assigned the correct CRS. Distinguish assigning metadata (`set_crs`, only with authoritative evidence about existing coordinates) from reprojecting coordinates (`to_crs`). Do not silently relabel coordinates to make an assertion pass. Check a transformed known control coordinate or independently sourced bounds. See `crs_label_transform`.
3. **Geometry:** inspect null/empty, type, validity and coordinate finiteness as required. Shapely `is_valid` diagnoses individual geometry structural validity, not overlaps or gaps between different features. Use `is_valid_reason`/`explain_validity` to report failures. `make_valid` is a transformation, not proof that a repair preserves intended meaning: inspect changed geometry type, component count, area, attributes, and semantic effects. Never repair source data silently in a test.
4. **Topology and relations:** state the feature-level rule first (e.g., no overlap, coverage without gaps, containment, adjacency, one-to-one spatial assignment). Geometry validity does not imply layer topology. Use spatial index/spatial predicates for candidate pairs, and test boundaries explicitly: `within` versus `covered_by`/`intersects` differ at boundaries. Check duplicate/overlapping pairs only if prohibited by the domain; intersections can be legitimate. Validate expected join cardinality and unmatched/duplicated IDs.
5. **Measurements/operations:** verify planar versus geodesic interpretation, CRS units, buffering/area/length tolerances, precision model, and operation-specific edge behavior. Use known-answer geometries with simple coordinates and independently calculate expected results; test projection distortion/units where meaningful. For overlays/dissolves, test key attributes, coverage/area conservation where mathematically appropriate, and geometry types—not merely row count.
6. **Serialization:** write to a temporary path, reopen it, and check CRS, schema, count, IDs, geometry equality appropriate to the format's precision, and nodata/encoding metadata. Round-trip equality can reveal IO loss but cannot prove the initial data were correct.

## Raster data: metadata, grid, masks, and values

Check the expected CRS, width/height, band count/order, dtype, transform, bounds, resolution, nodata/mask semantics, scale/offset and units when part of the contract. A raster's grid is defined by dimensions, CRS, and affine transform; equal bounds/resolution alone do not prove pixel alignment (origin/rotation may differ). Compare transforms with exact equality only if expected deterministic; otherwise use documented coordinate precision/tolerance. For alignment across rasters, test CRS, transform/origin, pixel size/rotation, dimensions, and pixelwise masks, not just footprints.

Use Rasterio's valid-data masks (`read_masks`) or masked reads when nodata/mask/alpha can matter. In GDAL-style valid masks, nonzero is valid; a legitimate value such as zero must not be mistaken for nodata merely because of an assumed sentinel. Compare validity mask and values separately; compare values only over the intended common-valid pixels. A dataset mask's combination across bands may differ from per-band masks. See `raster_masks`.

For numerical comparisons, use `numpy.testing.assert_allclose` or explicit error summaries with justified `rtol`/`atol`; document units and why tolerance is appropriate. Do not use a broad tolerance to hide wrong resampling, shifts, or unit conversion. Test nodata boundaries, edges, NaN/Inf if possible, integer overflow/casting, resampling method, and all-nodata/empty windows. For reproject/resample tests, build a tiny hand-checkable raster and assert transform, output shape, mask, and values. Separate interpolation differences from georeferencing errors. Large rasters: read representative windows and/or streamed summaries, but include a complete pass where the requirement demands global properties.

## Implementation patterns and failure interpretation

- Use pytest fixtures for tiny synthetic geometries and rasters, `tmp_path` for file IO, and parametrization for distinct conditions. Make each assertion diagnostic (feature ID, band/window, expected/actual CRS/grid/value).
- Exercise the actual pipeline path for integration/serialization tests, but retain focused unit tests around transformations and edge cases.
- Keep examples in the repository aligned to the installed API versions. Assert explicit expected exceptions for bad inputs rather than swallowing warnings/errors.
- On failure, preserve a minimal reproducer, input identifiers, software/library versions, CRS/grid metadata, and validity/mask summary. Classify as broken input assumption, implementation defect, dependency/environment mismatch, or incorrect oracle before changing data or tolerance.
- Do not mark a failing test as xfail or skip simply to make CI green. Explain intentional unsupported dependencies and distinguish skipped coverage from passed checks.

### Geographic falsification and diagnosis

Include a plausible but false map result designed to pass a superficial structural test: for example, a correctly typed road line connected through an overpass, a raster of plausible values shifted one pixel, or demographic polygons joined to the wrong vintage. Verify that the test suite detects the error using process-specific evidence or known reference geography. After a failure, diagnose whether it arose from the input's scientific meaning, spatial support, transformation or implementation. Do not weaken an assertion until geographic correctness has been established independently.

## Expected outcomes and verification

A useful test suite produces clear pass/fail results tied to requirements; isolates which layer failed; includes counterexamples that demonstrate sensitivity; and documents residual uncertainty. For every high-impact test, ask: would a CRS-label-only error, a half-pixel grid shift, a valid zero treated as nodata, a boundary point, an empty geometry, or a silent geometry repair pass incorrectly? If yes, improve the oracle/assertion.

Verify the test harness itself with mutation-like negative fixtures: wrong CRS, altered coordinate, reordered rows when order matters, invalid geometry, duplicate ID, one-pixel shift, changed mask, or value outside tolerance. Confirm expected assertion catches each relevant change. Check end-to-end exports by reopening them with the same declared contract; independently inspect selected failures and compare a small known-answer result by another method. Report what was actually checked, dependency/version constraints, skipped/unavailable checks, assumptions, and untested global properties. This skill is general guidance—not a substitute for a domain specification or authoritative reference dataset.

## Evidence notes

Decision rules are bundled with this skill: `gdf_compare`, `raster_masks`, and `crs_label_transform`. Primary inspected sources include GeoPandas equality-testing and projection documentation, Rasterio nodata/mask documentation, Shapely validation implementation, and pytest parametrization documentation. These establish API semantics, not project-specific correctness criteria. The exact installed versions should be checked before copying API calls.

## Decision rules and supporting evidence

### gdf_compare

When: Comparing a GeoDataFrame result to an expected GeoDataFrame/fixture.

Action: Establish whether the intended geographic identity, spatial relation, topology and observation support are preserved; compare real-world control cases and IDs as needed. Then use geopandas.testing.assert_geodataframe_equal with CRS checking, and configure order/type/normalization/precision only when those settings preserve the geographic test oracle—not merely to silence failures.

Limits: Exact topological equality is not proof data are in the correct place; ignoring row/column order is valid only when order is not part of the contract. API options vary across GeoPandas versions; check installed docs/pins.

Check: Run a negative fixture differing only in CRS and another differing in geometry/order to establish that configured comparisons catch contractually significant changes.

Sources: [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.testing.assert_geodataframe_equal.html), [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.testing.assert_geodataframe_equal.html), [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.testing.assert_geodataframe_equal.html)

### raster_masks

When: Checking raster validity or comparing raster values in the presence of nodata, alpha, or mask bands.

Action: Inspect per-band masks with Rasterio read_masks/read(masked=True) and treat nonzero GDAL valid-mask values as valid; compare both masks and values only where the comparison contract says cells are valid.

Limits: Do not infer valid cells from a single sentinel when an explicit mask/alpha may govern; mask conventions and multiband dataset-mask logic matter. This does not verify georeferencing or correct values.

Check: Create a small raster fixture containing valid zero-valued data and masked cells; verify valid-mask polarity, mask alignment, and value comparisons exclude invalid cells.

Sources: [Nodata Masks — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html?highlight=NoData), [Nodata Masks — rasterio 1.5.1.dev0 documentation](https://rasterio.readthedocs.io/en/latest/topics/masks.html?highlight=NoData)

### crs_label_transform

When: Input CRS metadata is missing/suspect or a pipeline transforms geometry between coordinate reference systems.

Action: Treat CRS assignment and coordinate reprojection as different operations: assign/override CRS only when authoritative evidence identifies what existing coordinates mean; use to_crs for coordinate conversion. Verify known control coordinates/bounds and plausible area of use, not just the output CRS label.

Limits: No automated CRS metadata inspection proves coordinates are correctly located. CRS authority, axis order, datum operation/grid availability, and area of use can affect results; escalate if source CRS is uncertain.

Check: Use a small known coordinate fixture and test the transformed control point against a separately documented expected location/tolerance; ensure a CRS-label-only change does not pass as a reprojection.

Sources: [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/projections.rst.txt), [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/projections.rst.txt), [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/projections.rst.txt)

### test_oracle

When: A test asserts a GIS output against an expected value or reference dataset.

Action: Derive the expected outcome from the explicit contract, a reviewed known-answer fixture, a control point, or an independent computation; use GIS-aware equality assertions and test meaningful negative cases. Don't use self-comparison or plausibility as the sole oracle.

Limits: A software assertion verifies only the coded condition. Independent computation can repeat shared assumptions or library behavior; report oracle provenance and any remaining uncertainty.

Check: Mutate a known-good fixture in a requirement-relevant way (e.g., change CRS, coordinate, mask, or expected ID) and confirm the assertion fails; independently recompute at least one known-answer example.

Sources: [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.testing.assert_geodataframe_equal.html), [GeoPandas 1.1.2.dev98+g9cbc0d2f9.d20260511 documentation](https://geopandas.org/en/latest/docs/reference/api/geopandas.testing.assert_geodataframe_equal.html)

### pytest_matrix

When: The same GIS function or assertion must behave correctly across multiple input families, edge conditions, or optional dependency environments.

Action: Use pytest fixtures for reusable test setup and parametrization for distinct input cases; keep independent cases distinguishable and report failures per case. Keep environment-dependent integrations separate from core logic checks.

Limits: Parametrization does not create an oracle; do not combine unrelated cases into opaque combinations or require optional GIS packages for tests that do not need them. Consult version-pinned pytest documentation.

Check: Run a parametrized example with one failing edge case and confirm pytest identifies the particular case; check non-GIS tests run in a minimal dependency environment where feasible.

Sources: [How to parametrize fixtures and test functions](https://docs.pytest.org/en/stable/how-to/parametrize.html), [How to parametrize fixtures and test functions](https://docs.pytest.org/en/stable/how-to/parametrize.html)

### test_scope

When: Starting validation of an unfamiliar geospatial dataset, operation, output, or pipeline.

Action: Name the object under test and acceptance contract first; separate input quality, algorithm semantics, export/round-trip behavior, and pipeline integration. Select assertions only for requirements that apply to that object.

Limits: If project specification/reference data are missing, report defensible descriptive checks separately from unverified analytical correctness; do not invent domain rules or reject solely for missing nonessential metadata.

Check: For a sample task, map each acceptance criterion to one or more assertions and each assertion back to its source; remove checks with no requirement or explicit rationale.

Sources: [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/projections.rst.txt)

### validity_vs_topology

When: Using per-feature geometry-validity checks to decide whether a multi-feature layer satisfies spatial topology requirements.

Action: Treat geometry well-formedness and between-feature relations as separate properties. If overlap/gap/containment/adjacency matters, test the specified spatial predicate between relevant features (use spatial indexing for scale) and explicit boundary behavior.

Limits: Shapely predicates answer geometric relations, not whether overlap is permitted by domain policy; the correct rule, coordinate precision, and performance approach depend on the dataset contract.

Check: Test a pair of individually valid polygons that overlap and confirm the geometry-validity check passes while a separate prohibited-overlap assertion fails; test a touching-only pair according to chosen predicate semantics.

Sources: [Predicates — Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/predicates.html), [Predicates — Shapely 2.1.2 documentation](https://shapely.readthedocs.io/en/stable/predicates.html)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual guidance; no executable helper functions or passing executable checks are included. The package has not been independently validated against a supplied reference suite.
- APIs and semantics depend on installed GeoPandas, Shapely, Rasterio/GDAL, PyProj, NumPy, pytest and driver versions; verify pinned versions and project-specific docs.
- No domain specification, sample data, target schema, CRS requirements, raster grid, or accuracy tolerance was provided. The skill intentionally gives conditional checks rather than universal acceptance thresholds.
- A fresh baseline-versus-skill comparison was advisory only and explicitly did not establish correctness or independent validation.
