# Python GIS for Healthcare Facility Cartography

## Purpose and scope

Use this skill to prepare and communicate accurate maps of healthcare facility locations and related descriptive measures with Python geospatial tools. It covers facility point/reference maps, choropleths, spatial joins, and a decision boundary between simple proximity and modeled access. It does not determine which facilities are authoritative, make a legal/privacy ruling, or establish service quality, utilization, clinical capacity, or population need from locations alone.

Assume inputs may be CSVs, GeoPackages, shapefiles, web services, or tabular facility registers; coordinate systems, definitions, recency, licenses, audience, geography, and intended use may be unknown. Resolve important uncertainty or make bounded, visible assumptions. Do not assume a fixed facility schema or that a map intended for one country/scale is the future task.

Typical stack: pandas, GeoPandas, Shapely, pyproj, Matplotlib; rasterio/xarray for rasters and an appropriate network/routing or travel-time model for accessibility. Check installed package versions and documentation: APIs change. Use a local projected CRS for local planar metrics; choose a projection for the analysis extent and purpose rather than mechanically using Web Mercator or a guessed UTM zone.

## Geographic service reality before hospital cartography

A map of hospital coordinates is an inventory of *reported locations*, not proof that a population can obtain clinical care. The geographic problem first specifies which services, patients and service territories are relevant.

1. **Establish hospital ontology and location:** A headquarters address, parent system, hospital campus, ward, mobile clinic and emergency entrance are different geographic objects. Confirm service type, operating status/date, facility IDs and co-located services before rendering one dot per row.
2. **Define population and intended inference:** Distinguish maps for *where facilities are situated* from maps of *supply per resident*, *geometric proximity* and *reachable care*. Jurisdictional facility counts may omit providers used by nearby residents across a border.
3. **Represent meaningful context:** Urban/rural settlement, barriers, transport corridors, regional referral services, cross-border catchments and incomplete geocoding matter differently for an inventory versus an accessibility claim.
4. **Select the appropriate geographic measurement:** A nearest-facility map is a geometric screening depiction; a network access claim requires eligible services and a credible travel mode/time graph. A regional capacity pattern requires actual capacity definitions and compatible population denominators.
5. **Diagnose visual service gaps:** An apparently empty county may be served by hospitals just beyond its boundary or missing from a dated inventory; dots clustered in a city may represent one multi-service campus rather than several independent providers.

**Decision record:** facility type and geographic entity, reference date, service eligibility, populations/territories represented, location accuracy, map purpose, and limitations on capacity/access claims.

## First decide what the map can claim

Clarify (or state assumptions about): audience and decision; study extent and scale; facility definition and types/services; operational date/status; geographic accuracy needed; whether the goal is location, counts, or population access; data licenses and disclosure limits. Geocode accuracy is use-dependent: a town-level location may suffice for broad planning, while navigation or fine-scale analysis needs more precise, validated positions. Do not silently promote a planning-grade approximate geocode to an exact facility entrance.

Separate evidence from assumptions:

- **Facility presence/location:** supported by a documented and sufficiently current facility source, with record definition and geocode quality qualified.
- **Counts or types:** supported only by the included records and stated classification. A total is not a total for an area unless the source coverage and reporting unit justify that interpretation.
- **Access/coverage:** requires population origins and a defined destination/service, plus a defensible distance, route or travel-time method. A nearest point is not access.
- **Capacity, quality, utilization or need:** requires those attributes and appropriate evidence; facility points alone cannot support them.

If an unresolved issue changes the conclusion, ask for clarification when possible; otherwise proceed descriptively and label the limitation rather than fabricate an answer.

## 1. Inspect and prepare source data

1. Preserve the original data and stable facility identifiers. Record source/provider, extraction and update dates, license/terms, geographic coverage, facility definition, service/type fields, operational-status meaning, coordinate provenance and known limitations. A national master list may be authoritative in its jurisdiction, but the label or a WHO directory entry does not prove that a particular file is complete/current.
2. Inspect schema, units, nulls, coordinate field names/order, geometry types, CRS metadata, feature counts, duplicates and spatial extent. Distinguish a duplicate record from colocated facilities, multiple services at one site, or a campus with multiple points. Do not deduplicate by coordinates alone.
3. Check longitude/latitude values only when the source is known to use geographic coordinates: longitude within [-180, 180], latitude within [-90, 90], non-null, plausible study extent, and no obvious lat/lon swap. Range-valid coordinates can still be wrong. Compare a sample against an authoritative register or permitted reference imagery; preserve uncertainty rather than snapping questionable points without a documented rule.
4. Validate temporal consistency among facility status, population, boundaries, roads and thematic attributes. Keep inactive/unknown status distinct from confirmed operating status; do not silently drop unknowns.
5. Retain an audit trail: input/output record counts, IDs, exclusions, repairs, field mappings, CRS transforms, join results and software versions.

Example: create points from a CSV known to contain WGS84 longitude and latitude. Replace field names and the CRS only when verified from metadata; `set_crs` declares what existing coordinates mean, whereas `to_crs` transforms coordinates.

```python
import pandas as pd
import geopandas as gpd

raw = pd.read_csv("facilities.csv")  # preserve raw source separately
lon_col, lat_col = "longitude", "latitude"  # confirm names and coordinate order
valid = (raw[lon_col].between(-180, 180) & raw[lat_col].between(-90, 90)
         & raw[lon_col].notna() & raw[lat_col].notna())
review = raw.loc[~valid].copy()  # investigate; do not silently discard
facilities = gpd.GeoDataFrame(
    raw.loc[valid].copy(),
    geometry=gpd.points_from_xy(raw.loc[valid, lon_col], raw.loc[valid, lat_col]),
    crs="EPSG:4326",  # only if source metadata confirms WGS84 lon/lat
)
print("input", len(raw), "mapped", len(facilities), "review", len(review))
print("CRS", facilities.crs, "bounds", facilities.total_bounds)
```

This checks coordinate ranges, not actual positional accuracy, facility legitimacy, status, completeness, or the right to republish the data.

## 2. CRS and spatial operations

A CRS defines how coordinates relate to places on Earth. Never treat coordinates in different CRSs as aligned. `set_crs(...)` assigns CRS metadata without moving coordinates; use only if the existing coordinates' CRS is known. `to_crs(...)` transforms coordinates. For distance/area/buffer work, use a suitable projected CRS with known units and acceptable distortion over the analysis area. For large, polar, multi-zone, or global work, consider a purpose-appropriate equal-area/distance projection or ellipsoidal geodesic methods. Do not calculate metres by applying planar GeoPandas distance to EPSG:4326 degrees. Web Mercator is often useful for web display but is not a general measurement CRS.

```python
# Example only: choose a CRS suited to the actual study area and operation.
analysis_crs = "EPSG:XXXX"  # placeholder: select/justify, do not copy literally
facilities_m = facilities.to_crs(analysis_crs)
admin_m = admin.to_crs(analysis_crs)  # transform boundaries to same CRS
assert facilities_m.crs == admin_m.crs
```

Spatial join choice matters: point-in-polygon is a containment/assignment operation, not nearest facility; boundary points and overlapping polygons need an explicit rule. Use stable IDs and inspect unmatched and multiple-match records. GeoPandas `sjoin_nearest` calculates planar geometry distances in CRS units and can return multiple records for equidistant ties; if used, select a suitable metric CRS, choose facility type/status first, expose ties, and do not mistake straight-line distance for travel distance.

```python
# In a suitable projected CRS; geometry layers and units have been checked.
nearest = gpd.sjoin_nearest(
    origins_m, facilities_m, how="left", distance_col="straight_line_m"
)
# Check origins_m ID uniqueness: ties may produce multiple result rows.
```

For administrative counts, spatially join facility points to the correct dated boundaries, decide how points on borders are assigned, and aggregate by stable boundary ID. Reconcile joined counts with source totals and explicitly identify unassigned facilities. Use a crosswalk/validated key join instead if the source includes matching administrative codes; name-based joins alone are fragile.

## 3. Design the map for its measure, scale and reader

- Point symbols communicate locations; use a small number of legible visual categories for meaningful facility/service types. A point's position is not a building footprint or guaranteed public entrance. Label only useful, verified names. At dense scales, use clustering, density/hexbin summaries or scale-dependent aggregation, and state what aggregation means. Do not move points to make them look more separated unless displacement is disclosed.
- Distinguish facility categories with color/shape, not a numerical hierarchy that the data do not support. Symbol size should represent a genuine quantitative attribute with a clearly described scale; do not imply bed capacity, workload, or quality from facility type or count alone.
- Choropleths encode area-level continuous or ordinal values. When comparing places, use interpretable denominators (for example, population-based rates when the question concerns population), and state numerator, denominator, units, reference period, geography and data source. A raw count may answer a workload question but is not a population-adjusted comparison. Avoid choropleths of point locations; use points for facilities.
- Select continuous color ramps or classes to fit the variable and task. Quantiles support relative ranking but give classes with unequal value spans; equal intervals preserve value intervals but can leave classes empty; natural breaks adapt to this data and can make maps across dates/areas incomparable if recalculated. For comparisons, use consistent, justified class breaks and color scale. Show explicit class bounds, units, missing/no-data distinctly, and indicate suppressed/generalized areas honestly. Check skew/outliers rather than accepting default linear colors or automatic class breaks without review.
- Establish hierarchy: geographic context should orient but not overpower; limit basemap detail, label clutter, and competing symbols. Include informative title, study extent, legend, scale where meaningful, date, source/credits, caveat, and projection when useful. For web tiles, follow provider attribution/terms and align display CRS. Design for the actual output size and accessibility (contrast, color-vision deficiency, legible labels, non-color cues).

Python sketch (replace field names, units and scheme after inspecting data; ensure valid denominators):

```python
# admin has polygons; `facility_rate` has already been calculated and checked.
ax = admin.plot(
    column="facility_rate", cmap="YlOrRd", legend=True,
    missing_kwds={"color": "lightgrey", "label": "No data"},
    edgecolor="white", linewidth=0.25,
)
facilities.plot(ax=ax, color="#23395B", markersize=8, edgecolor="white", linewidth=0.3)
ax.set_axis_off()
ax.set_title("Facilities per 10,000 residents — [area], [reference year]")
```

GeoPandas plotting option signatures vary. Check installed docs; inspect the saved/printed image, not just whether the code runs. Build a legend whose labels explicitly show the variable's unit/class breaks; add source/date and caveat in the final layout. If points and polygons are overlaid, project to one display CRS first.

## 4. When the question is about access

A Euclidean nearest-facility map can be a transparent screening proxy where its limitation is acceptable. Label it **straight-line distance to the nearest included facility**, not travel time, access, catchment, or coverage. Select eligible destinations by service and operational status first; report unmatched origins, equidistant ties, and facility definition.

For meaningful travel-time or population-coverage analysis, identify and document: population origins and date; destination facilities and service/status; network or raster resolution and completeness; travel mode; road/path speeds; terrain, water, barriers, season/weather and transport constraints; facility capacity when relevant; threshold/catchment definition; and how population is allocated. Use a network shortest-path approach where a usable network exists; use a friction-surface/cost-distance approach where movement off-network is important and inputs support it. Validate local paths/speeds and perform plausible scenario/sensitivity comparisons. Summarize the population reachable (with a justified denominator) rather than implying that unpopulated land area equals population served. Travel-time models are modeled estimates, not observed individual journeys. Geographic proximity does not establish affordability, acceptability, opening hours, available service, quality, utilization or effective coverage.

## 5. Provenance, privacy and publication

Facility location data may have reuse restrictions or context-specific sensitivity. Verify license, attribution, terms, update date, sharing agreement, jurisdictional policy and disclosure risk before exporting the data or map. A facility point alone is not automatically patient health information; linking it to patient/household data or a sensitive site may create risks. Minimize released attributes and precision when needed; keep any restricted exact coordinates out of public outputs. Do not plot patient-level coordinates without explicit authority, protections and a valid need. For privacy-sensitive results, aggregation/generalization itself can mislead, so label it and retain an auditable protected source.

Publish source, date, units, method, CRS/measurement interpretation, relevant uncertainty and material omissions. Keep data lineage and transformations reproducible. Do not imply completeness, operational status or official endorsement solely from a basemap or source label.

## Common failure modes and expected outcomes

| Failure | Why it matters | Better action / expected result |
|---|---|---|
| Assigning EPSG:4326 to projected coordinates, or vice versa | Geometries plot in the wrong place or metrics are meaningless | Confirm source CRS, set metadata only when known, then transform; layers align and bounds are plausible |
| Measuring in degrees or Web Mercator without considering distortion | Distances/areas are misinterpreted | Use suitable projection/geodesic method; label units; verify a known location/distance |
| Treating every duplicate coordinate as a duplicate facility | Campuses and distinct sites/services are lost | Check stable IDs, names and source definitions; preserve valid co-located records |
| Dropping invalid, missing, unknown-status, or unmatched records without reporting | Map suggests false completeness | Keep a review table and count exclusions/unknowns; show gaps/caveats |
| Mapping raw area counts as relative access or need | Larger/populous areas dominate and readers infer unsupported comparisons | Match measure to question; use justified denominators or population-weighted analysis |
| Calling nearest straight-line distance travel time/access | Roads, terrain, barriers, mode and eligibility are ignored | Label proxy or build and validate a context-specific travel model |
| Default classes, colors, symbols, or basemap | Legend may conceal skew, missingness, overlap, or incomparable scales | Inspect distributions, class breaks and final rendered figure; keep comparable maps on common scales |
| Treating a facility list as complete/current or publicly shareable | Decisions may reflect coverage bias, stale status or a license breach | Verify lineage, date, status, coverage, terms and publication risk |

Expected deliverable: a map that faithfully represents the available records at its intended scale, a reproducible transformation/analysis, an audit summary, and concise caveats explaining source coverage, temporal status, coordinate precision, measurement and access assumptions. If the evidence is insufficient, a qualified descriptive location map is better than an unsupported access claim.

### Geography-specific verification

Inspect an ambiguous campus with multiple provider records, an administrative headquarters, a remote settlement and a hospital just across the jurisdiction boundary when present. Check whether each marker represents an actual eligible service location with usable access, not merely a postal/geocoded position. If a choropleth rate or apparent underserved region changes under cross-border care or population distribution assumptions, report the interpretation limit rather than restyling the map.

## Verification checklist

Before handoff, verify both data and rendered artifact:

- Counts reconcile: source, retained, excluded, mapped, spatially matched and aggregated feature counts; facility IDs and duplicate/tie behavior explained.
- Coordinates/geometry are plausible for the study extent; CRS exists, units are correct, layers align, and metric method suits the extent. Validate sample locations against a permitted source.
- Spatial joins use intended predicates; border/unmatched/multiple matches are handled and reported. Test representative records manually.
- Rates use the right numerator/denominator and date; class boundaries, missingness and units in legend agree with calculated data. For access, inspect routes/network coverage, unreachable population, modeled assumptions and sensitivity.
- Render at final resolution/size; visually inspect point overlap, extent, clipping, label hierarchy, contrast, legend, scalebar, attribution and caveats. Ensure facility markers correspond to the records and no unintended sensitive fields/coordinates are exposed.
- Confirm files reopen; preserve source versions, code/configuration, CRS, key parameters and output metadata. Record what was validated and what remains uncertain.

## Evidence and limits

The guidance draws on WHO's geolocated health-facility initiative and a WHO MFL geocoding module (the inspected geocoding module is explicitly a 2017 draft), current GeoPandas documentation for CRS, nearest joins and choropleths, and a peer-reviewed operational accessibility study from rural Madagascar. Those sources support the stated decision principles; their examples are not universal local policy or model parameters. No jurisdiction, dataset, map image, user audience, release policy, or installed package environment was provided, so no specific CRS, class breaks, legal determination, dataset completeness claim, or travel-time model has been verified here. No runnable project-specific workflow or independent evaluation is supplied.

## Decision rules and supporting evidence

### quality-purpose-bound

When: When facility lists have uncertain definitions, provenance, dates, coordinate quality, or operational status—or geocoding precision is not obviously fit to the map's intended use.

Action: Specify the actual geographic healthcare entities needed for the map—clinical site versus administrative location, active service and patient territory—before evaluating data quality. Then document source, license, extraction/update date, facility definition and status; retain IDs and raw coordinates; inspect nulls, duplicates, out-of-area points, coordinate order/ranges, plausible siting, and representative records. Choose geocode precision based on use; flag unresolved records rather than silently dropping or snapping them. Treat any registry's authority/completeness as a claim requiring confirmation.

Limits: The WHO MFL geocoding module is marked draft (2017); use it as process guidance, not current jurisdictional policy. Automated range checks do not establish location truth; point duplicates may represent campuses or distinct facilities. Never infer operating status from a point alone.

Check: Produce a quality summary with input/output row counts, unique ID and duplicate counts, missing/bad-coordinate counts, spatial extent, exclusions/overrides and coordinate validation sample; compare a stratified sample with an authoritative register/source of record and inspect the map for implausible placements.

Sources: [Untitled](https://wiki.ohie.org/download/attachments/28836615/6-Geocoding%20the%20MFL%20May.pdf?api=v2&modificationDate=1495728416564&version=1)

### crs-metric-operations

When: Before overlay, buffer, distance, area, nearest-facility, or network operations, or when combining layers whose CRS is unknown or different.

Action: Choose the location model, CRS and distance method from whether the map is an inventory, an in-region facility count, or a feasible travel/access question; a point location alone does not define clinical access. Then check CRS metadata and coordinate units; assign/set CRS only when the source CRS is known (never as a substitute for transformation); transform all layers explicitly to a suitable local projected CRS for planar distance/area, or use geodesic methods when regional/global extent or projection distortion makes planar metrics unsuitable. For display, align layers in a common CRS.

Limits: A projected CRS is not automatically appropriate at every extent; UTM zone estimates are not a universal choice for multi-zone/global work. GeoPandas nearest joins use planar geometry and CRS units, not road travel distance. Do not measure in longitude/latitude degrees.

Check: Assert all layers have non-null, suitable CRS; inspect transformed bounds and units; confirm sample control locations overlay expected administrative polygons; compare a known short geodesic distance with projected distance and document material differences.

Sources: [Projections — GeoPandas 1.1.4+0.g91ec4af.dirty documentation](https://geopandas.org/en/stable/docs/user_guide/projections.html), [GeoPandas 1.2.1.dev0+g199fc53c8.d20260928 documentation](https://geopandas.org/en/stable/docs/reference/api/geopandas.sjoin_nearest.html)

### design-matches-measure

When: When selecting point symbols, aggregation, color mapping, classification, choropleth, legend, or map scale for a healthcare facility map.

Action: Match encoding to the variable: points for locations; distinct shapes/colors for a small set of meaningful categories; restrained size scaling only for a valid quantitative attribute; aggregate/cluster when points overlap at display scale. Use choropleths for area-level measurements, preferably rates/proportions with stated denominator and suitable areal units rather than raw facility counts when comparing areas. Choose classes/continuous scales to suit decision and distribution; label units, date, classes, missing areas, and source.

Limits: Raw counts may be appropriate for workload totals but are not population-adjusted comparisons. Equal-count quantiles aid rank comparison but hide value gaps; natural breaks obscure direct cross-map comparisons if recomputed. Avoid implying capacity or quality from facility type/count alone. Always test the rendered figure; no scheme substitutes for context.

Check: Reconcile plotted features and class counts with source summaries; inspect legend against actual breaks/units, missing-data treatment and denominator; render at target size and inspect overlap, contrast, labels, scale, extent, and grayscale/color-vision readability.

Sources: [Choropleth maps — GeoPandas 1.1.2.dev143+gffb3ceba6.d20260907 documentation](https://geopandas.org/en/latest/docs/user_guide/choropleth.html), [Choropleth maps — GeoPandas 1.1.2.dev143+gffb3ceba6.d20260907 documentation](https://geopandas.org/en/latest/docs/user_guide/choropleth.html)

### access-is-model-not-nearest-point

When: When a user asks about access, coverage, catchments, underserved populations, travel time, or equitable access—not merely facility locations.

Action: Separate point distribution from accessibility. Use nearest Euclidean distance only as a clearly labeled screening proxy. For travel-time or population coverage, combine population origins, verified functional/service-appropriate facilities, a suitable road/path or friction surface, barriers/terrain, transport mode and context-specific speeds; if facility capacity matters, represent it explicitly. Align dates, calculate population-weighted coverage, and show scenario assumptions/sensitivity.

Limits: A map or nearest-point join does not measure affordability, acceptability, opening hours, service availability, quality, or utilization. Routing and friction surfaces are modeled estimates; validate networks/speeds locally. A study's rural Madagascar parameters do not transfer elsewhere.

Check: Check facility service/status definitions, population coverage and denominator, network connectivity/extent and barriers, travel mode/speed assumptions, timestamps, unreachable origins, and sampled routes/time against local knowledge or observed GPS/field data; compare alternative plausible scenarios and label uncertainty.

Sources: [Improving geographical accessibility modeling for operational use by local health actors](https://link.springer.com/article/10.1186/s12942-020-00220-6), [Improving geographical accessibility modeling for operational use by local health actors](https://link.springer.com/article/10.1186/s12942-020-00220-6)

### publication-privacy-lineage

When: Before distributing interactive/static maps, geocoded lists, or facility-level attributes—especially for sensitive, restricted, or fragile locations or when linked with patient/community data.

Action: Confirm source attribution, license/permissions, update date and status; review facility disclosure sensitivity, agreements, jurisdictional constraints, and re-identification/linkage risk. Publish only necessary precision/attributes; consider generalized or restricted outputs when warranted. Separate public facility data from any patient-level data and do not map patient or household coordinates unless specifically authorized, protected, and necessary.

Limits: This is a risk-review prompt, not a legal determination. Facility location is not automatically protected health information, and not automatically safe to publish; requirements vary by jurisdiction and context. Do not fabricate certainty or conceal material generalization.

Check: Maintain a source/license/date and transformation log; perform a pre-release review of precision and linked attributes; test exported files for unintended fields/coordinates and ensure map credits, date, caveats, and any generalization are apparent.

Sources: [Untitled](https://wiki.ohie.org/download/attachments/28836615/6-Geocoding%20the%20MFL%20May.pdf?api=v2&modificationDate=1495728416564&version=1), [Geolocated Health Facilities Data initiative](https://who.int/data/GIS/GHFD)

## Build verification status

provisional. This does not establish superiority to the base model.

- Provisional conceptual skill; no current executable checks passed or were available. The Python snippets are instructional patterns and have not been run against a particular installed GeoPandas/Matplotlib environment.
- No dataset, jurisdiction, map audience, source license, intended map scale, privacy policy, or example image was provided; therefore no dataset fitness, legal compliance, CRS selection, map rendering, or computed result is validated.
- The WHO geocoding module inspected is explicitly a 2017 draft; GeoPandas documentation is version-specific; the accessibility study is context-specific and its parameters must not be transferred without local validation.
- No independent reference suite or external review was available. Publication does not demonstrate semantic correctness or superiority to a baseline agent.
