# Python GIS reference map design

## Capability and scope

Use this skill to create and quality-check static reference maps: maps whose primary purpose is locating places, recognizing features, and understanding spatial relationships. It covers vector and raster data, CRS/projection, extent and scale, visual hierarchy, labels/legends, Python implementation, and export. The default stack is GeoPandas + Shapely/pyproj + Matplotlib; use Rasterio for rasters and QGIS/PyQGIS layouts when Matplotlib is insufficient. Check installed library versions and signatures before relying on current documentation examples.

This is not a recipe for thematic analysis, validating the truth of attributes, authoritative boundary production, or navigation. Do not assume the audience, scale, output dimensions, authoritative source, or positional accuracy. Ask for requirements that affect the map; otherwise state bounded assumptions and disclose unknowns.

## Geography-first contract for a reference map

A reference map helps a reader **recognize actual places and understand their spatial relationships**, not merely view well-styled geometries. Begin with the geographic task: locating an entrance, interpreting a travel corridor, distinguishing neighboring jurisdictions, identifying river crossings, or situating a study area in its regional landscape. Those tasks determine which features must be present and accurate.

**Decision sequence:** (1) name the places, relationships and audience's geographic knowledge; (2) identify authoritative features, positional precision, date and map scale necessary for those claims; (3) decide which physical and administrative structures matter, such as connected roads, passable crossings, water barriers, settlement locations, jurisdictional borders and nested regions; (4) select projection, extent and generalization based on which distances, directions and small features must remain recognizable; (5) then choose typography, symbology and layout.

Geographic omissions can be more serious than aesthetic clutter: a simplified route can appear to cross an impassable river, a missing island can distort a jurisdiction, and a boundary shown with false precision can suggest an unwarranted legal claim. Inspect whether labels correspond to correct settlements and whether thematic symbols or attractive basemaps obscure geographic orientation.

**Geographic decision record:** locating question, essential geographic features/relationships, source authority and vintage, map scale/accuracy, projection and generalization rationale, potentially misleading omissions, and uncertainty about the mapped world.

## Work from decisions, not a fixed template

### 1. Define the map's job

Identify audience, principal locating task, geographic coverage, print/screen medium, dimensions, intended scale (if fixed), and whether the map must support measurement. These determine projection, level of detail, label density, and layout. If unknown, choose a legible default and say what it is; do not pretend the map meets an unspecified scale/accuracy requirement.

A reference map's visual hierarchy should usually put the geographic context first, then the features readers need to find, and supporting labels/annotations after that. Do not style all layers equally. Use subdued backgrounds, clear contrast for important reference features, and controlled line weights/point sizes appropriate to the final physical size. Do not rely on color alone; use shape, line pattern, or labels where useful. Categories should be distinguishable without implying a numeric order. Use quantitative encoding only where data support it; this skill is not a substitute for thematic-map classification guidance.

### 2. Audit the source data before styling

For each layer, inspect: source/provenance and date; feature count; CRS; bounds; geometry types; null/empty and invalid geometries; fields needed for labels/categories; duplicates and unexpected outliers. Verify coordinates are plausible for the stated region. A CRS describes how coordinates relate to Earth; it is not merely a display preference.

Never confuse `set_crs` and `to_crs`:

- Use `set_crs(...)` only to assign known CRS metadata to coordinates that have none (for example, a documented longitude/latitude table). It does not move coordinates.
- Use `to_crs(...)` to transform coordinates when the source CRS is known and the map needs another CRS.
- If CRS is absent or contradictory and cannot be established from reliable metadata or the data provider, stop transformations and disclose the uncertainty. Do not guess from coordinate ranges alone.
- Keep source data intact; write prepared copies and log transformations/filters.

Invalid geometry repair is not a cosmetic step. Use Shapely `is_valid`/`make_valid` only when required for a downstream operation or when artifacts are present; inspect results because repair can split geometry or change a Polygon into a GeometryCollection. Check counts, geometry types, bounds, and representative features before/after. Geometry validity does not establish completeness, positional accuracy, or authority.

### 3. Choose a projection and scale appropriate to the extent

All flat map projections distort something. Select by geography and task: a suitable local/national projected CRS for regional maps and ground-distance scale bars; an equal-area projection when area comparison matters; conformal projections when local shapes/angles matter; and an appropriate world projection for global overview. Avoid choosing a projection solely because it is already in the data. For multi-zone or very large areas, assess distortion across the whole frame rather than assuming one local CRS works uniformly. For global/dateline-crossing geometry, inspect wrap/splitting and densify long edges where needed before transformation: straight vertex-to-vertex segments may not represent intended geodesic boundaries.

Use `pyproj.CRS` metadata to inspect whether a CRS is geographic/projected, axis units, and area of use. A small tested preflight helper is included in [`map_utils.py`](map_utils.py): `crs_plan(source_crs, target_crs=None, require_projected=False)` validates a known source and target CRS and reports whether transformation is required. It does not transform geometries, validate coordinate plausibility, or select the right projection for you. After reprojection, compare all transformed layers and expected region bounds. A projected CRS generally uses planar units but distance/scale can still vary across the map. A scale bar must match the plotted map extent, projection, and units. Do not create scale bars from raw EPSG:4326 degrees or copy a numeric ratio to a resized figure. For wide areas or high-accuracy measurement, compute geodesic distance or use a GIS layout scale-bar implementation appropriate to the map projection; state limitations.

### 4. Frame and compose the map

Choose extent from the task and relevant features, adding enough margin for context and labels without wasting map area. Check that intended features are not clipped. If the map needs local detail plus broad context, use an inset rather than shrinking all features to illegibility. Do not change extent accidentally as layers are plotted: set final x/y limits explicitly after adding all layers. Preserve the map's geographic aspect: in projected coordinates use equal x/y unit aspect unless there is a deliberate, documented reason not to. For a raster image, use its transform/CRS and origin conventions; do not assume array row/column values are map coordinates.

Use a deliberate layer order (`zorder`): typically polygon fills first, then boundaries, hydrography/roads, points, and labels, adapted to the task. Avoid thick polygon outlines or dense background detail overpowering important features. Generalize/filter clutter only when appropriate to scale and disclose meaningful omission. For points that overlap, use label placement/decluttering or aggregation appropriate to the task rather than simply shrinking until unreadable.

Include a title that identifies place/topic and, when useful, time. A legend should explain non-obvious symbols and match what is actually drawn; simplify it and group entries rather than exposing every technical layer name. Labels need a clear hierarchy, readable size at target output dimensions, contrast/halo where needed, and a collision strategy. GeoPandas/Matplotlib are useful for straightforward maps but do not provide a complete sophisticated label-placement engine; use adjustText or a GIS labeling engine (e.g. QGIS) for dense labels and verify manually.

Add map furniture only when it helps: legend, scale bar, north indicator, graticule/coordinates, projection/CRS, sources/date, acknowledgments, or inset. Do not add a north arrow automatically to every north-up map. On a rotated grid or projection with significant meridian convergence, distinguish grid north from true north. Include attribution and licensing for external basemaps. An online basemap is a dependency, not free anonymous decoration: confirm terms, attribution, network availability, privacy implications, and reproducibility. Prefer an archived/local basemap or omit it when delivery must be reproducible/offline.

### 5. Implement in Python with explicit choices

For fast exploratory or simple static maps, layer GeoPandas plots onto a shared Matplotlib axes. For publication composition with exact placements, labels, scale bars, graticules, insets, or multi-page consistency, build a Matplotlib Figure with explicit axes and tested helper functions, or use a QGIS/PyQGIS print layout. Keep versions and code in the deliverable. The following is a sketch: replace `roads`, `places`, and `area` with inspected GeoDataFrames and choose an appropriate projected CRS and bounds for the actual region.

```python
import matplotlib.pyplot as plt

# Prepare all vector layers consistently first, after confirming each source CRS.
fig, ax = plt.subplots(figsize=(8, 6), layout="constrained")
area.plot(ax=ax, facecolor="#f3f0e8", edgecolor="#77736b",
          linewidth=0.5, zorder=1)
roads.plot(ax=ax, color="#b65f45", linewidth=0.65, zorder=2)
places.plot(ax=ax, color="#173f5f", markersize=16, zorder=3)
ax.set_xlim(xmin, xmax)        # final bounds in the plotted CRS
ax.set_ylim(ymin, ymax)
ax.set_aspect("equal")         # projected x/y units have equal visual scale
ax.set_axis_off()
ax.set_title("Place and useful context", loc="left")
fig.savefig("reference-map.png", dpi=300, facecolor="white")
fig.savefig("reference-map.pdf", facecolor="white")
```

The code is illustrative, not an all-purpose map generator: `layout="constrained"` availability depends on Matplotlib version; use explicit layout settings if needed. GeoPandas plotting calls and legend behavior are version-sensitive. For map layers with several symbol types, manually build or inspect the legend rather than assuming merged automatic legends communicate intent. Avoid `bbox_inches="tight"` when a fixed pixel/page extent is required unless the resulting dimensions are checked.

For raster data, inspect CRS, affine transform, bounds, no-data, band meaning and resolution using Rasterio. Reproject/warp the raster when overlaying it with vectors in another CRS rather than stretching pixels as if their row/column coordinates were geographic. Select resampling according to data: nearest for categorical classes; continuous interpolation such as bilinear/cubic where suitable for continuous values. Check range/no-data and the rendered alignment. Do not invent color ramps or band meanings without metadata.

Do not hand-code a scale bar as a fixed screen-length line that silently breaks when extent/layout changes. For a compact local projected map, a scale bar can be a line in data coordinates with a distance expressed in the CRS's linear units; compute its display position/length from the current axes transform and validate it after final limits/layout. For production layouts use a tested helper or QGIS scale-bar object tied to its map item. Apply a similar caution to north arrows: it should match actual map orientation, not be pasted in regardless of projection/rotation.

## Common failures and their remedies

- **Layers far apart or wildly scaled:** likely missing/wrong CRS, degree/metre confusion, or coordinates mislabeled. Check source metadata and bounds; do not “fix” by shifting coordinates manually. Set CRS only from evidence, then transform.
- **A map plots but shape is distorted:** source CRS may be geographic or unsuitable for extent. Choose purpose-appropriate projection and inspect distortion at the frame edge; equal aspect fixes x/y unit rendering, not projection distortion.
- **Features disappear:** check filtering, null geometries, z-order, bounds, invalid geometry behavior, and whether the data actually cover the map. Don't silently drop rows to make plotting succeed.
- **Unexpected clipping/whitespace:** check axes autoscaling, final bounds/aspect, legends outside axes, constrained/tight layout, and output crop. Inspect exported image/page, not only notebook view.
- **Unreadable map:** judge at target size. Too much detail, too many labels, thin lines, poor contrast, long legend, or an oversized legend usually require generalization and hierarchy, not a higher DPI alone.
- **Misleading scale bar/ratio:** verify units, CRS, axis limits, map frame dimensions, and projection distortion. A ratio scale is invalidated by resizing/cropping; a graphical scale bar usually survives proportional resize, but only if tied to the actual map frame.
- **Wrong/empty legend:** automatic plotting legends may merge categories across layers or reflect plotting implementation details. Explicitly construct meaningful entries and compare each to rendered symbols.
- **Basemap mismatch or inconsistency:** reproject data as required, honor provider attribution/licensing, and check zoom/resolution. A tile basemap's Web Mercator scale varies with latitude and is not authoritative positional truth.
- **Export looks different:** fonts, backend, DPI, transparency, tight bounding box, or rasterization can change appearance and dimensions. Reopen the actual artifact and inspect it.

### Geographic truth and orientation check

Use known places and representative boundary, river-crossing or route features (when relevant) to test whether the reader can correctly identify what connects, separates or contains what. Inspect whether a line simplification changes apparent connectivity, a label is placed on the wrong component of a multipart place, or a generalized boundary implies unsupported jurisdictional precision. Compare map feature placement with trusted geographic reference evidence where available. Technical CRS correctness and a legible export do not independently establish a truthful reference map.

## Verification: three independent layers of evidence

1. **Spatial/data checks:** log source and output CRS; assert expected feature counts and bounds; inspect null/empty/invalid geometry counts; confirm layers overlap known geography; verify transformations and units; compare known landmarks or a trusted reference where available. Use explicit tolerances based on source accuracy, not arbitrary universal thresholds. For categorical reference data ensure no required categories were silently filtered.
2. **Cartographic review:** inspect the *exported* map at the intended screen size or physical print size. Check hierarchy, extent, clipping, overlap, label legibility/collisions, visual contrast, symbol/legend agreement, orientation, scale-bar length/units, title/context, source notes, and attribution. Ask a reader unfamiliar with the code to locate representative features when stakes warrant. Code assertions cannot establish that a map is clear or meaningful.
3. **Artifact/reproducibility checks:** reopen PNG/JPEG with an image reader and PDF/SVG with appropriate tools; check file size, dimensions/page size, expected colors/background, and no missing layers/fonts. Re-run from the recorded inputs/settings. Record Python/library versions, source dataset versions/date, CRS choice, filters/repairs, extent, figure size/DPI, export format, and online dependencies. Report unresolved positional accuracy, legal/authoritative status, or unmet requirements.

Expected result is a map whose reference features are spatially aligned and findable, whose graphic hierarchy works at its delivery size, and whose output/reproduction assumptions are stated. A successful Python call or nonempty image file is not proof of geographic correctness or cartographic quality.

## Assumptions and tested status

Assumes static mapping, local input data and a Python GIS stack; online connectivity and optional packages are not guaranteed. Library interfaces evolve; check installed versions and documentation. Evidence referenced by this skill is chiefly official GeoPandas, Shapely, Matplotlib and QGIS documentation. No independent user-supplied evaluation set was available. Visual suitability still requires human review. The illustrative plotting sketch is not a tested drop-in production layout.

## Decision rules and supporting evidence

### crs_choose_and_transform

When: A layer is missing CRS metadata, layers use different CRSs, or the source CRS is unsuitable for the intended map extent, scale bar, or visual shape.

Action: Inspect metadata and coordinates first. Assign CRS only when independently known and missing; otherwise use to_crs to transform. Choose a projection fit to map extent and purpose, preserve source data, and verify overlays/landmarks after transformation. Use projected linear units for planar distances and scale bars; geographic degrees are not meters.

Limits: Never infer a missing CRS solely because coordinates look plausible. Every planar projection distorts; large/global/dateline geometries may need splitting or densification before reprojection, and a projected CRS does not eliminate scale variation.

Check: Log each layer's input CRS and chosen target CRS; assert CRS objects agree after transformation; compare bounds against expected region and inspect known landmarks and layer alignment. For measurements, verify units and calculate/check map scale at the intended area.

Sources: [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/projections.rst.txt), [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/projections.rst.txt)

### data_audit_before_cartography

When: Preparing supplied spatial data for a reference map or diagnosing unexpected omissions, displaced features, plotting failures, or geometry artifacts.

Action: Audit per-layer CRS, bounds, geometry types, feature counts, null/empty/invalid geometries, important fields, and duplicates. Repair only when necessary and preserve an audit of edits; after make_valid re-check geometry type and counts since repair may split or change a polygon to a collection. Do not silently delete features or infer authoritative meaning.

Limits: Validity is not positional accuracy, completeness, correctness, or legal authority. A repair can alter topology or result types; invalidity may not affect rendering, so avoid destructive processing unless needed.

Check: Record before/after feature counts, geometry-type counts, CRS and bounds; run is_valid and null/empty checks after changes; visually compare representative features and confirm intended features remain.

Sources: [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/projections.rst.txt), [https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html](https://shapely.readthedocs.io/en/stable/reference/shapely.make_valid.html)

### design_for_reader_and_scale

When: Selecting styling, geographic extent, labels, legend, or map furniture for a reference map.

Action: Identify the geographic locating task and real relationships the reader must correctly recognize—settlements, roads and connections, water barriers, nested boundaries and key landmarks. Use their source accuracy, feature scale and geographic importance to set extent, scale, projection and generalization first; only then establish visual hierarchy and symbols, keeping necessary connections and locations intact. Choose extent with padding and context, use unobtrusive background features and stronger emphasis for the intended locating task. Use legible, meaning-consistent symbols/labels and a legend that explains every non-obvious symbol. Add scale bar, north indicator, graticule, title, sources, and acknowledgments only when they help interpretation; scale bar must correspond to map CRS/extent. North arrow is optional for an unrotated north-up map; projection-specific convergence can make grid north differ from true north.

Limits: Do not encode unverified attribute meanings. Avoid dense labels, unnecessary map furniture, and categorical colors that imply order. A map cannot make every scale of detail simultaneously legible; generalization/filtering must be disclosed if consequential.

Check: Review at intended output size for hierarchy, legibility, clipping, overlap, contrast, and balance; verify legend matches drawn symbols, all relevant geography lies in frame, scale bar units/length are defensible, orientation is accurate, and sources/attribution are present.

Sources: [9. Map Production — QGIS Documentation documentation](https://docs.qgis.org/3.34/en/docs/gentle_gis_introduction/map_production.html), [9. Map Production — QGIS Documentation documentation](https://docs.qgis.org/3.34/en/docs/gentle_gis_introduction/map_production.html), [9. Map Production — QGIS Documentation documentation](https://docs.qgis.org/3.34/en/docs/gentle_gis_introduction/map_production.html)

### python_layout_export

When: Choose between a quick plot, a hand-built Matplotlib composition, or a GIS layout engine for the intended output.

Action: Use GeoPandas .plot(ax=...) for fast exploratory/simple static maps; construct explicit Matplotlib figures/axes and hand-build legend/layout/labels for custom figures. Use QGIS/PyQGIS print layout or a tested layout helper if reliable scale bars, grids, insets, repeated pages, or precise production layout are needed. Pin/check versions; make layer order explicit (zorder), set axis bounds/aspect, figure dimensions, typography, export format/DPI; use vector PDF/SVG for scalable line/text where feasible and rasterize dense imagery selectively. Save script, data provenance, CRS/style/extent parameters and outputs.

Limits: GeoPandas plot defaults and legend behavior may vary by version; plotting alone is not a complete publication layout or labeling engine. `bbox_inches='tight'` can change image dimensions; DPI affects raster outputs, not geographic accuracy. Never draw a decorative scale bar disconnected from map extent/projection.

Check: Re-run the script from clean inputs; reopen the output with an image/PDF library; assert nonzero file size, expected pixel/page dimensions, and format; visually inspect rendered export at target size and compare against settings. Check the code's API calls against installed package versions.

Sources: [Untitled](https://docs.geopandas.org/en/stable/_sources/docs/user_guide/categorical.rst.txt), [https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html](https://matplotlib.org/stable/api/_as_gen/matplotlib.pyplot.savefig.html)

### verify_map_independently

When: A map script completes, an export exists, or the map is delivered to a user.

Action: Treat these as separate claims: spatial/data integrity, cartographic communication, and file integrity. Run assertions on CRS, extents, geometries, feature coverage, layer alignment, and intended scale; independently inspect rendered image at delivery size for label collisions, contrast, clipping, symbol/legend consistency, and hierarchy; reopen the output and check format/dimensions/page size. Record data sources, date, CRS, scale/projection assumptions, filtering/repairs, export settings, attribution, and unresolved accuracy/authority issues.

Limits: Automated checks cannot establish that styling is meaningful, labels are unambiguous, the map suits its intended reader, source data are authoritative, or positional accuracy meets a use case. Human review or external ground truth may be unavailable; report that rather than claiming full validation.

Check: Keep an explicit QA record with findings and exceptions; use independent known landmarks or trusted reference layers for geography when available; perform visual review of actual exported pixels/pages, not just the notebook display.

Sources: [Untitled](https://geopandas.org/en/stable/_sources/docs/user_guide/projections.rst.txt), [9. Map Production — QGIS Documentation documentation](https://docs.qgis.org/3.34/en/docs/gentle_gis_introduction/map_production.html)

## Build verification status

self_checks_passed. This does not establish superiority to the base model.

- Only the CRS preflight helper has executable self-authored tests; the illustrative plotting workflow and cartographic advice have not been validated against an independently supplied evaluation suite.
- No independent visual/design review or ground-truth spatial validation was performed; future maps still require inspection of actual exported outputs and their source-data accuracy/authority.
- Guidance assumes static vector/raster reference maps and common Python GIS packages; workflows and API behavior should be checked against installed library versions and task-specific CRS/data requirements.
